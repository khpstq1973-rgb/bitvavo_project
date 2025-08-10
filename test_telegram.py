import requests

TELEGRAM_TOKEN = "8386651709:AAEjA7Zy4EhDgMY3BE8nb8J_TuEbUW2aU-o"
CHAT_ID = "581687964"

message = "✅ تست موفقیت‌آمیز نوتیفیکیشن تلگرام از ربات ترید"

url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
payload = {"chat_id": CHAT_ID, "text": message}

r = requests.post(url, data=payload)
print(r.status_code, r.text)
