import json
import os
import re
import hashlib
from pathlib import Path

import feedparser
import requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
MAX_PRICE = 1000
FEEDS_FILE = Path("feeds.json")
SEEN_FILE = Path("seen.json")

def load_json(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    response = requests.post(url, data={
        "chat_id": CHAT_ID,
        "text": text[:3900],
        "disable_web_page_preview": False,
    }, timeout=20)
    response.raise_for_status()

def price_from(text):
    # Finds simple price forms such as 500 €, 500 eur, or 500€
    matches = re.findall(r"(?<!\d)(\d[\d\s]{0,8})\s*(?:€|eur)\b?", text.lower())
    values = []
    for item in matches:
        try:
            values.append(int(re.sub(r"\s", "", item)))
        except ValueError:
            pass
    return min(values) if values else None

def main():
    feeds = load_json(FEEDS_FILE, [])
    seen = set(load_json(SEEN_FILE, []))
    new_seen = set(seen)
    sent = 0

    if not feeds:
        print("feeds.json is empty: no listing sources configured yet.")
        return

    for feed_url in feeds:
        parsed = feedparser.parse(feed_url)
        if parsed.bozo and not parsed.entries:
            print(f"Could not read feed: {feed_url}")
            continue

        for entry in parsed.entries:
            link = entry.get("link", "")
            title = entry.get("title", "(pealkiri puudub)")
            summary = entry.get("summary", "")
            unique = entry.get("id") or link or hashlib.sha256(
                (title + summary).encode("utf-8")
            ).hexdigest()

            if unique in seen:
                continue

            text = f"{title}\n{summary}\n{link}".strip()
            price = price_from(text)

            # If a clear price is above 1000 €, skip it.
            # If no price can be detected, send it for manual checking.
            new_seen.add(unique)
            if price is not None and price > MAX_PRICE:
                continue

            message = f"🚗 UUS KUULUTUS\n{title}"
            if price is not None:
                message += f"\nHind: {price} €"
            else:
                message += "\nHind: kontrolli kuulutusest"
            if link:
                message += f"\n{link}"

            try:
                send_telegram(message)
                sent += 1
            except Exception as exc:
                print(f"Telegram send failed: {exc}")

    SEEN_FILE.write_text(
        json.dumps(sorted(new_seen), ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    print(f"Sent {sent} new listing(s).")

if __name__ == "__main__":
    main()
