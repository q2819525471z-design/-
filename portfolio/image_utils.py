import os
import uuid
from pathlib import Path
from PIL import Image

from config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE, THUMB_WIDTH, COVERS_DIR, WORKS_DIR, THUMBS_DIR


def validate_image(file) -> str | None:
    """Returns error message if invalid, None if valid."""
    if not file or not file.filename:
        return "请选择文件"

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return f"不支持的文件格式 {ext}，仅支持 {', '.join(ALLOWED_EXTENSIONS)}"

    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    if size > MAX_FILE_SIZE:
        return f"文件过大 ({size // 1024 // 1024}MB)，最大 10MB"

    return None


def save_and_thumbnail(file, dest_dir: str) -> tuple[str, str]:
    """
    Save original image and generate thumbnail.
    Returns (original_filename, thumb_filename).
    """
    ext = os.path.splitext(file.filename)[1].lower()
    name = uuid.uuid4().hex[:12] + ext

    os.makedirs(dest_dir, exist_ok=True)
    os.makedirs(THUMBS_DIR, exist_ok=True)

    # Save original (with compression)
    img = Image.open(file.file)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    orig_path = os.path.join(dest_dir, name)
    img.save(orig_path, quality=85, optimize=True)

    # Generate thumbnail (400px wide)
    w, h = img.size
    thumb_h = int(h * THUMB_WIDTH / w)
    thumb = img.resize((THUMB_WIDTH, thumb_h), Image.LANCZOS)
    thumb_path = os.path.join(THUMBS_DIR, name)
    thumb.save(thumb_path, quality=75, optimize=True)

    return name, name


def delete_images(filenames: list[str]):
    """Delete images from covers/works/thumbs directories."""
    for fn in filenames:
        for d in (COVERS_DIR, WORKS_DIR, THUMBS_DIR):
            path = os.path.join(d, fn)
            if os.path.exists(path):
                os.remove(path)
