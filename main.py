Telegram Auto Movie & Series Release Bot (ALL industries – FULL PRO + DB + Series)

Author: Gboy

Features:

- Posters / thumbnails

- Streaming platform tags (Netflix, Prime, Disney+)

- Language & industry coverage (Hollywood, Bollywood, K-Drama, Anime)

- Faster checks (30 minutes)

- Persistent database (never reposts even after restart)

- Auto-pin hot releases

- Genre tags

- IMDb link button

- Separate posts for movies vs series

- Night-only posting option

import requests import time from datetime import datetime import json import os

================== CONFIG ==================

TMDB_API_KEY = "3be5308507e8d70a216f4535e1dbe8a5" TELEGRAM_BOT_TOKEN = "8470802560:AAETOZtPv8GNRGKl4JQO0MbJv1ddm692UTg" CHANNEL_ID = "@Gboymarti" CHECK_INTERVAL = 60 * 30  # 30 minutes POSTED_MOVIES_DB_FILE = "posted_movies.json" POSTED_SERIES_DB_FILE = "posted_series.json" IMAGE_BASE = "https://image.tmdb.org/t/p/w500" NIGHT_ONLY = False  # Set True to post only at night (20:00-06:00)

Load posted movies database

if os.path.exists(POSTED_MOVIES_DB_FILE): with open(POSTED_MOVIES_DB_FILE, 'r') as f: POSTED_MOVIES = set(json.load(f)) else: POSTED_MOVIES = set()

Load posted series database

if os.path.exists(POSTED_SERIES_DB_FILE): with open(POSTED_SERIES_DB_FILE, 'r') as f: POSTED_SERIES = set(json.load(f)) else: POSTED_SERIES = set()

============================================

def save_db(): with open(POSTED_MOVIES_DB_FILE, 'w') as f: json.dump(list(POSTED_MOVIES), f) with open(POSTED_SERIES_DB_FILE, 'w') as f: json.dump(list(POSTED_SERIES), f)

def send_photo_to_telegram(photo_url, caption, pin=False): url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto" payload = { "chat_id": CHANNEL_ID, "photo": photo_url, "caption": caption, "parse_mode": "HTML" } r = requests.post(url, data=payload) if pin and r.status_code == 200: msg_id = r.json()['result']['message_id'] requests.post(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/pinChatMessage", data={"chat_id": CHANNEL_ID, "message_id": msg_id, "disable_notification": True})

def fetch_new_movies(): today = datetime.utcnow().date() params = { "api_key": TMDB_API_KEY, "sort_by": "release_date.desc", "primary_release_date.lte": today, "with_release_type": "3|4", "vote_count.gte": 5 } r = requests.get(f"https://api.themoviedb.org/3/discover/movie", params=params) return r.json().get("results", [])

def fetch_new_series(): today = datetime.utcnow().date() params = { "api_key": TMDB_API_KEY, "sort_by": "first_air_date.desc", "first_air_date.lte": today, "vote_count.gte": 5 } r = requests.get(f"https://api.themoviedb.org/3/discover/tv", params=params) return r.json().get("results", [])

def get_providers(item_id, type='movie'): url_type = 'movie' if type=='movie' else 'tv' r = requests.get(f"https://api.themoviedb.org/3/{url_type}/{item_id}/watch/providers", params={"api_key": TMDB_API_KEY}) data = r.json().get("results", {}) providers = [] for region in ["US", "IN", "KR", "JP"]: if region in data and "flatrate" in data[region]: for p in data[region]["flatrate"]: providers.append(p["provider_name"]) return list(set(providers))[:3]

def format_caption(item, type='movie'): title = item.get("title") if type=='movie' else item.get('name') release = item.get("release_date") if type=='movie' else item.get('first_air_date') rating = item.get("vote_average") lang = item.get("original_language", "").upper() item_id = item.get("id") genres = [g['name'] for g in item.get('genre_ids', [])] genre_text = ', '.join(genres) if genres else 'General'

providers = get_providers(item_id, type)
provider_text = ", ".join(providers) if providers else "Theatrical / Digital"

imdb_link = f"https://www.imdb.com/title/tt{item_id}/"

type_label = "MOVIE" if type=='movie' else "SERIES"

return (
    f"🎬 <b>NEW {type_label} RELEASE</b>\n\n"
    f"🎞 <b>Title:</b> {title}\n"
    f"📅 <b>Release:</b> {release}\n"
    f"⭐ <b>Rating:</b> {rating}\n"
    f"🌍 <b>Language:</b> {lang}\n"
    f"🎭 <b>Genre:</b> {genre_text}\n"
    f"📺 <b>Available on:</b> {provider_text}\n"
    f"🔗 <a href='{imdb_link}'>IMDb Link</a>\n\n"
    f"🔥 Follow {CHANNEL_ID}"
)

def main(): url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage" requests.post(url, data={"chat_id": CHANNEL_ID, "text": "🤖 Movie & Series Auto-Post Bot FULL PRO + DB + Series is LIVE!"})

while True:
    now = datetime.utcnow().hour
    if NIGHT_ONLY and not (20 <= now or now < 6):
        time.sleep(CHECK_INTERVAL)
        continue

    try:
        # Movies
        movies = fetch_new_movies()
        for movie in movies:
            movie_id = movie.get("id")
            if movie_id not in POSTED_MOVIES:
                POSTED_MOVIES.add(movie_id)
                save_db()
                poster = movie.get("poster_path")
                caption = format_caption(movie, 'movie')
                pin_post = movie.get('vote_average', 0) >= 8
                if poster:
                    send_photo_to_telegram(IMAGE_BASE + poster, caption, pin=pin_post)
                time.sleep(6)

        # Series
        series_list = fetch_new_series()
        for series in series_list:
            series_id = series.get('id')
            if series_id not in POSTED_SERIES:
                POSTED_SERIES.add(series_id)
                save_db()
                poster = series.get('poster_path')
                caption = format_caption(series, 'series')
                pin_post = series.get('vote_average', 0) >= 8
                if poster:
                    send_photo_to_telegram(IMAGE_BASE + poster, caption, pin=pin_post)
                time.sleep(6)

    except Exception as e:
        print("Error:", e)

    time.sleep(CHECK_INTERVAL)

if name == "main": main()