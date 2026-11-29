"""Evening Telegram reminder to fill the e-Mandi CAPTCHA for the daily mandi bhav post.

The workflow starts early (GitHub's timer is often late) and this waits until REMIND_AT.
REMIND_NOW=1 sends immediately, marked as a test.

Secrets (env): TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
"""
import os
import time
from datetime import datetime, timedelta, timezone

import requests

IST = timezone(timedelta(hours=5, minutes=30))
REMIND_AT = (18, 30)
LINK = "https://eanugya.mp.gov.in/Inward_Quote.aspx"


def message(now, test):
    head = "🧪 टेस्ट: " if test else ""
    return (f"{head}🌾 मंडी भाव का समय — {now:%d-%m-%Y}\n\n"
            "1. कंप्यूटर पर Claude खोलें और लिखें: mandi bhav\n"
            "2. e-Mandi पेज पर ज़िला Neemuch, मंडी और आज की तारीख चुनें\n"
            "3. CAPTCHA भरें और “देखें” दबाएँ\n"
            "4. Claude को लिखें: done\n\n"
            f"पेज: {LINK}\n"
            "वीडियो आपकी मंज़ूरी के बिना पोस्ट नहीं होगा।")


def main():
    token, chat = os.environ["TELEGRAM_BOT_TOKEN"].strip(), os.environ["TELEGRAM_CHAT_ID"].strip()
    test = os.environ.get("REMIND_NOW", "") == "1"
    now = datetime.now(IST)
    if not test:
        due = now.replace(hour=REMIND_AT[0], minute=REMIND_AT[1], second=0, microsecond=0)
        wait = (due - now).total_seconds()
        if wait > 0:
            print(f"waiting {wait / 60:.0f} minutes", flush=True)
            time.sleep(wait)
        now = datetime.now(IST)
    try:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=60,
                          json={"chat_id": chat, "text": message(now, test), "disable_web_page_preview": True}).json()
    except Exception as e:      # the error text can contain the URL with the token
        raise SystemExit(f"Telegram failed: {type(e).__name__}")
    if not r.get("ok"):
        raise SystemExit(f"Telegram failed: {r.get('description')}")
    print("reminder sent")


if __name__ == "__main__":
    main()
