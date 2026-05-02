import os
import time
from datetime import datetime, timezone

from fastapi import FastAPI, Request, Form, UploadFile, File, Depends
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
# Jinja2Templates not used due to Python 3.14 weakref cache key issue
from starlette.middleware.sessions import SessionMiddleware

from auth import init_default_user, login, logout, require_admin
from config import (BASE_DIR, SECRET_KEY, DEFAULT_SITE_CONFIG, CATEGORIES,
                    BUDGET_OPTIONS, SHOOT_TYPES, STATIC_DIR, COVERS_DIR,
                    WORKS_DIR, THUMBS_DIR)
from data import (get_albums, get_album, save_album, delete_album,
                  get_bookings, get_booking, save_booking,
                  get_site_config, save_site_config,
                  get_rate_limits, save_rate_limits)
from image_utils import validate_image, save_and_thumbnail, delete_images

app = FastAPI(title="Cos Photography Portfolio")
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
from jinja2 import Environment, FileSystemLoader
env = Environment(loader=FileSystemLoader(os.path.join(BASE_DIR, "templates")), cache_size=0)

class _Templates:
    def __init__(self, env):
        self.env = env
    def TemplateResponse(self, name, context, status_code=200):
        template = self.env.get_template(name)
        return HTMLResponse(template.render(context), status_code=status_code)

templates = _Templates(env)

init_default_user()


def get_config():
    return get_site_config() or DEFAULT_SITE_CONFIG


# ── Frontend Routes ──

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    config = get_config()
    albums = get_albums()
    featured = [a for a in albums if a.get("is_featured")]
    return templates.TemplateResponse("index.html", {
        "request": request, "config": config, "featured": featured
    })


@app.get("/works", response_class=HTMLResponse)
async def works(request: Request, category: str = "全部"):
    config = get_config()
    albums = get_albums()
    if category != "全部":
        albums = [a for a in albums if a.get("category") == category]
    return templates.TemplateResponse("works.html", {
        "request": request, "config": config, "albums": albums,
        "categories": CATEGORIES, "current_category": category
    })


@app.get("/works/{album_id}", response_class=HTMLResponse)
async def work_detail(request: Request, album_id: str):
    config = get_config()
    album = get_album(album_id)
    if not album:
        return RedirectResponse("/works")
    return templates.TemplateResponse("work_detail.html", {
        "request": request, "config": config, "album": album
    })


@app.get("/pricing", response_class=HTMLResponse)
async def pricing(request: Request):
    config = get_config()
    return templates.TemplateResponse("pricing.html", {
        "request": request, "config": config
    })


@app.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    config = get_config()
    return templates.TemplateResponse("about.html", {
        "request": request, "config": config
    })


@app.get("/booking", response_class=HTMLResponse)
async def booking_page(request: Request):
    config = get_config()
    return templates.TemplateResponse("booking.html", {
        "request": request, "config": config,
        "shoot_types": SHOOT_TYPES, "budget_options": BUDGET_OPTIONS
    })


@app.post("/booking", response_class=HTMLResponse)
async def booking_submit(request: Request):
    config = get_config()
    form = await request.form()

    # Rate limit: 60s per IP
    client_ip = request.client.host if request.client else "unknown"
    limits = get_rate_limits()
    last_time = limits.get(client_ip, 0)
    now = time.time()
    if now - last_time < 60:
        return templates.TemplateResponse("booking.html", {
            "request": request, "config": config,
            "shoot_types": SHOOT_TYPES, "budget_options": BUDGET_OPTIONS,
            "error": "提交过快，请 60 秒后再试", "form_data": form
        })

    # Validate required fields
    name = (form.get("name") or "").strip()
    wechat = (form.get("wechat") or "").strip()
    shoot_type = (form.get("shoot_type") or "").strip()

    errors = []
    if not name or len(name) > 20:
        errors.append("请填写称呼(1-20字)")
    if not wechat:
        errors.append("请填写微信号")
    if not shoot_type:
        errors.append("请选择拍摄类型")

    if errors:
        return templates.TemplateResponse("booking.html", {
            "request": request, "config": config,
            "shoot_types": SHOOT_TYPES, "budget_options": BUDGET_OPTIONS,
            "error": "；".join(errors), "form_data": form
        })

    booking_data = {
        "name": name,
        "wechat": wechat,
        "shoot_type": shoot_type,
        "city": (form.get("city") or "").strip(),
        "budget": (form.get("budget") or "").strip(),
        "date_desired": (form.get("date_desired") or "").strip(),
        "note": ((form.get("note") or "").strip())[:500],
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    }
    save_booking(booking_data)

    # Update rate limit
    limits[client_ip] = now
    save_rate_limits(limits)

    return templates.TemplateResponse("booking.html", {
        "request": request, "config": config,
        "shoot_types": SHOOT_TYPES, "budget_options": BUDGET_OPTIONS,
        "success": "预约提交成功！我会尽快通过微信联系您～"
    })


# ── Auth Routes ──

@app.get("/admin/login", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.post("/admin/login", response_class=HTMLResponse)
async def admin_login_submit(request: Request):
    form = await request.form()
    username = (form.get("username") or "").strip()
    password = (form.get("password") or "").strip()

    if login(request, username, password):
        resp = RedirectResponse("/admin", status_code=302)
        return resp
    return templates.TemplateResponse("login.html", {
        "request": request, "error": "账号或密码错误"
    })


@app.get("/admin/logout")
async def admin_logout(request: Request):
    logout(request)
    return RedirectResponse("/admin/login")


# ── Admin Routes (require login) ──

@app.get("/admin", response_class=HTMLResponse, dependencies=[Depends(require_admin)])
async def admin_dashboard(request: Request):
    config = get_config()
    albums = get_albums()
    bookings = get_bookings()
    return templates.TemplateResponse("admin.html", {
        "request": request, "config": config,
        "album_count": len(albums), "booking_count": len(bookings),
        "recent_bookings": sorted(bookings, key=lambda b: b.get("created_at", ""), reverse=True)[:5]
    })


@app.get("/admin/albums", response_class=HTMLResponse, dependencies=[Depends(require_admin)])
async def admin_albums_list(request: Request):
    config = get_config()
    albums = get_albums()
    return templates.TemplateResponse("admin_albums.html", {
        "request": request, "config": config, "albums": albums,
        "categories": CATEGORIES
    })


@app.get("/admin/albums/new", response_class=HTMLResponse, dependencies=[Depends(require_admin)])
async def admin_album_new(request: Request):
    config = get_config()
    return templates.TemplateResponse("admin_album_edit.html", {
        "request": request, "config": config, "album": None,
        "categories": CATEGORIES
    })


@app.post("/admin/albums/new", dependencies=[Depends(require_admin)])
async def admin_album_create(request: Request):
    form = await request.form()
    cover_file = form.get("cover")
    work_files = form.getlist("works")

    # Validate cover
    err = validate_image(cover_file) if cover_file and cover_file.filename else "请上传封面图"
    if err:
        config = get_config()
        return templates.TemplateResponse("admin_album_edit.html", {
            "request": request, "config": config, "album": None,
            "categories": CATEGORIES, "error": err, "form_data": form
        })

    # Save cover
    cover_name, _ = save_and_thumbnail(cover_file, COVERS_DIR)

    # Save works
    images = []
    for wf in work_files:
        if wf and wf.filename and not validate_image(wf):
            fn, _ = save_and_thumbnail(wf, WORKS_DIR)
            images.append({"filename": fn, "title": ""})

    tags_raw = (form.get("tags") or "").strip()
    tags = [t.strip() for t in tags_raw.split(",") if t.strip()] if tags_raw else []

    album_data = {
        "title": (form.get("title") or "").strip(),
        "category": (form.get("category") or "").strip(),
        "cover": cover_name,
        "images": images,
        "description": (form.get("description") or "").strip(),
        "date": (form.get("date") or "").strip(),
        "tags": tags,
        "is_featured": form.get("is_featured") == "on"
    }
    save_album(album_data)
    return RedirectResponse("/admin/albums", status_code=302)


@app.get("/admin/albums/{album_id}/edit", response_class=HTMLResponse, dependencies=[Depends(require_admin)])
async def admin_album_edit_page(request: Request, album_id: str):
    config = get_config()
    album = get_album(album_id)
    if not album:
        return RedirectResponse("/admin/albums")
    return templates.TemplateResponse("admin_album_edit.html", {
        "request": request, "config": config, "album": album,
        "categories": CATEGORIES
    })


@app.post("/admin/albums/{album_id}/edit", dependencies=[Depends(require_admin)])
async def admin_album_update(request: Request, album_id: str):
    album = get_album(album_id)
    if not album:
        return RedirectResponse("/admin/albums")

    form = await request.form()
    cover_file = form.get("cover")

    # Update cover if new one uploaded
    if cover_file and cover_file.filename:
        err = validate_image(cover_file)
        if err:
            config = get_config()
            return templates.TemplateResponse("admin_album_edit.html", {
                "request": request, "config": config, "album": album,
                "categories": CATEGORIES, "error": err
            })
        old_cover = album.get("cover", "")
        cover_name, _ = save_and_thumbnail(cover_file, COVERS_DIR)
        album["cover"] = cover_name
        if old_cover:
            delete_images([old_cover])

    # Delete selected existing work images
    delete_ids = form.getlist("delete_images")
    if delete_ids:
        removed_fns = []
        keep_images = []
        for i, img in enumerate(album.get("images", [])):
            if str(i) in delete_ids:
                removed_fns.append(img["filename"])
            else:
                keep_images.append(img)
        album["images"] = keep_images
        delete_images(removed_fns)

    # Append new work images
    work_files = form.getlist("works")
    for wf in work_files:
        if wf and wf.filename and not validate_image(wf):
            fn, _ = save_and_thumbnail(wf, WORKS_DIR)
            album["images"].append({"filename": fn, "title": ""})

    tags_raw = (form.get("tags") or "").strip()
    album["title"] = (form.get("title") or "").strip()
    album["category"] = (form.get("category") or "").strip()
    album["description"] = (form.get("description") or "").strip()
    album["date"] = (form.get("date") or "").strip()
    album["tags"] = [t.strip() for t in tags_raw.split(",") if t.strip()] if tags_raw else []
    album["is_featured"] = form.get("is_featured") == "on"

    save_album(album)
    return RedirectResponse("/admin/albums", status_code=302)


@app.post("/admin/albums/{album_id}/delete", dependencies=[Depends(require_admin)])
async def admin_album_delete(request: Request, album_id: str):
    album = delete_album(album_id)
    if album:
        fns = [album.get("cover", "")]
        fns += [img["filename"] for img in album.get("images", [])]
        delete_images([f for f in fns if f])
    return RedirectResponse("/admin/albums", status_code=302)


@app.get("/admin/bookings", response_class=HTMLResponse, dependencies=[Depends(require_admin)])
async def admin_bookings_list(request: Request):
    config = get_config()
    bookings = sorted(get_bookings(), key=lambda b: b.get("created_at", ""), reverse=True)
    return templates.TemplateResponse("admin_bookings.html", {
        "request": request, "config": config, "bookings": bookings
    })


@app.get("/admin/bookings/{booking_id}", response_class=HTMLResponse, dependencies=[Depends(require_admin)])
async def admin_booking_detail(request: Request, booking_id: str):
    config = get_config()
    booking = get_booking(booking_id)
    if not booking:
        return RedirectResponse("/admin/bookings")
    return templates.TemplateResponse("admin_booking_detail.html", {
        "request": request, "config": config, "booking": booking
    })


@app.get("/admin/settings", response_class=HTMLResponse, dependencies=[Depends(require_admin)])
async def admin_settings_page(request: Request):
    config = get_config()
    return templates.TemplateResponse("admin_settings.html", {
        "request": request, "config": config, "categories": CATEGORIES
    })


@app.post("/admin/settings", dependencies=[Depends(require_admin)])
async def admin_settings_save(request: Request):
    form = await request.form()

    # Build hero
    hero = {
        "title": (form.get("hero_title") or "").strip(),
        "subtitle": (form.get("hero_subtitle") or "").strip(),
        "bg_image": (form.get("hero_bg_image") or "").strip()
    }

    # Build about
    gear_raw = (form.get("about_gear") or "").strip()
    gear = [g.strip() for g in gear_raw.split("\n") if g.strip()] if gear_raw else []
    style_raw = (form.get("about_style") or "").strip()
    style_tags = [s.strip() for s in style_raw.split(",") if s.strip()] if style_raw else []

    about = {
        "avatar": (form.get("about_avatar") or "").strip(),
        "name": (form.get("about_name") or "").strip(),
        "intro": (form.get("about_intro") or "").strip(),
        "gear": gear,
        "style_tags": style_tags
    }

    # Build pricing (dynamic rows)
    pricing = []
    p_types = form.getlist("pricing_type")
    p_prices = form.getlist("pricing_price")
    p_units = form.getlist("pricing_unit")
    p_includes = form.getlist("pricing_includes")
    for i in range(len(p_types)):
        if p_types[i].strip():
            includes = [inc.strip() for inc in p_includes[i].split("\n") if inc.strip()] if i < len(p_includes) else []
            pricing.append({
                "type": p_types[i].strip(),
                "price": p_prices[i].strip() if i < len(p_prices) else "",
                "unit": p_units[i].strip() if i < len(p_units) else "套",
                "includes": includes
            })

    # Build social
    social = {
        "weibo": (form.get("social_weibo") or "").strip(),
        "bilibili": (form.get("social_bilibili") or "").strip(),
        "wechat": (form.get("social_wechat") or "").strip(),
        "email": (form.get("social_email") or "").strip()
    }

    config = {
        "hero": hero,
        "about": about,
        "pricing": pricing,
        "social": social
    }
    save_site_config(config)

    return RedirectResponse("/admin/settings", status_code=302)
