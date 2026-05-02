import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
STATIC_DIR = os.path.join(BASE_DIR, "static")
PHOTOS_DIR = os.path.join(STATIC_DIR, "photos")
COVERS_DIR = os.path.join(PHOTOS_DIR, "covers")
WORKS_DIR = os.path.join(PHOTOS_DIR, "works")
THUMBS_DIR = os.path.join(PHOTOS_DIR, "thumbs")

ALBUMS_FILE = os.path.join(DATA_DIR, "albums.json")
BOOKINGS_FILE = os.path.join(DATA_DIR, "bookings.json")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
SITE_CONFIG_FILE = os.path.join(DATA_DIR, "site_config.json")
RATE_LIMIT_FILE = os.path.join(DATA_DIR, "_rate_limit.json")

CATEGORIES = ["Cos正片", "场照", "棚拍", "外景", "人像写真", "后期修图"]
BUDGET_OPTIONS = ["500以下", "500-1000", "1000-2000", "2000-5000", "5000以上", "面议"]
SHOOT_TYPES = ["Cos正片", "场照", "棚拍", "外景", "人像写真", "后期修图", "其他"]

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
THUMB_WIDTH = 400

# Shared session secret (itsdangerous)
SECRET_KEY = "cos-photography-portfolio-secret-key-change-in-production"

DEFAULT_SITE_CONFIG = {
    "hero": {
        "title": "Yuki's Photography",
        "subtitle": "专注 Cosplay 摄影 · 捕捉角色的灵魂",
        "bg_image": ""
    },
    "about": {
        "avatar": "",
        "name": "Yuki",
        "intro": "大家好，我是 Yuki，一名热爱 Cosplay 文化的摄影师。入坑 5 年，专注于二次元角色还原摄影，擅长利用自然光与场景结合，呈现角色的灵魂与情感。\n\n无论是棚拍的精致布光，还是外景的氛围感，我都希望能将每一位 Coser 对角色的热爱，通过镜头完整地表达出来。",
        "gear": ["Sony A7M4", "Sony 24-70mm F2.8 GM II", "Sony 85mm F1.4 GM", "Godox V1 闪光灯"],
        "style_tags": ["日系", "情绪人像", "光影叙事", "角色还原", "氛围感"]
    },
    "pricing": [
        {"type": "Cos正片", "price": "800", "unit": "套", "includes": ["精修 20 张", "底片全送", "1 个场景", "含简单调色"]},
        {"type": "场照", "price": "300", "unit": "套", "includes": ["精修 10 张", "底片全送", "漫展跟拍", "当日交片"]},
        {"type": "棚拍", "price": "600", "unit": "小时", "includes": ["精修 15 张", "底片全送", "影棚费用另计", "专业布光"]},
        {"type": "外景", "price": "900", "unit": "套", "includes": ["精修 25 张", "底片全送", "1 个外景地", "含交通费"]},
        {"type": "人像写真", "price": "700", "unit": "套", "includes": ["精修 20 张", "底片全送", "1 个场景", "自然风格调色"]},
        {"type": "后期修图", "price": "50", "unit": "张", "includes": ["精修单张", "含调色磨皮", "2 次修改", "72h 交付"]}
    ],
    "social": {
        "weibo": "https://weibo.com",
        "bilibili": "https://bilibili.com",
        "wechat": "yuki_photo",
        "email": "yuki@example.com"
    }
}
