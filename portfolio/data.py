import json
import os
import uuid
from config import ALBUMS_FILE, BOOKINGS_FILE, USERS_FILE, SITE_CONFIG_FILE, RATE_LIMIT_FILE


def _read_json(path, default=None):
    if default is None:
        default = []
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# --- Albums ---

def get_albums():
    return _read_json(ALBUMS_FILE)


def get_album(album_id):
    albums = get_albums()
    for a in albums:
        if a["id"] == album_id:
            return a
    return None


def save_album(album_data):
    album_data["id"] = album_data.get("id") or uuid.uuid4().hex[:12]
    album_data.setdefault("images", [])
    album_data.setdefault("is_featured", False)
    albums = get_albums()
    existing = [a for a in albums if a["id"] != album_data["id"]]
    existing.append(album_data)
    _write_json(ALBUMS_FILE, existing)
    return album_data


def delete_album(album_id):
    albums = get_albums()
    album = next((a for a in albums if a["id"] == album_id), None)
    if album:
        albums.remove(album)
        _write_json(ALBUMS_FILE, albums)
        return album
    return None


# --- Bookings ---

def get_bookings():
    return _read_json(BOOKINGS_FILE)


def get_booking(booking_id):
    bookings = get_bookings()
    for b in bookings:
        if b["id"] == booking_id:
            return b
    return None


def save_booking(booking_data):
    booking_data["id"] = uuid.uuid4().hex[:12]
    bookings = get_bookings()
    bookings.append(booking_data)
    _write_json(BOOKINGS_FILE, bookings)
    return booking_data


# --- Users ---

def get_users():
    return _read_json(USERS_FILE, default={})


def save_users(users_data):
    _write_json(USERS_FILE, users_data)


# --- Site Config ---

def get_site_config():
    return _read_json(SITE_CONFIG_FILE, default=None)


def save_site_config(config_data):
    _write_json(SITE_CONFIG_FILE, config_data)


# --- Rate Limit ---

def get_rate_limits():
    return _read_json(RATE_LIMIT_FILE, default={})


def save_rate_limits(data):
    _write_json(RATE_LIMIT_FILE, data)
