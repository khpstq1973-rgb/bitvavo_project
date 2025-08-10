

# -*- coding: utf-8 -*-
import time
import requests
import hmac
import hashlib
import json
import logging

# ========= تنظیمات ضروری =========
API_KEY = '40a724b0c4c9a38a4a16bb2ab7f76c988dcd1c5de9662f3490bddace2259db81'
API_SECRET = '4caafd58f92142451a9bf701b9995531b376cbd99b1a21c7b3720de024b2ab718beed95e78013f0489255b5900d2cecf71262d27954541e0726e19cb8cd2daec'

TELEGRAM_TOKEN = '8386651709:AAEjA7Zy4EhDgMY3BE8nb8J_TuEbUW2aU-o'
CHAT_ID ='581687964'

MARKET = 'BTC-EUR'
BUY_AMOUNT = 0.001        # مقدار فروش
LAST_BUY_PRICE = 98000.0  # قیمت خرید آخر
TP_PCT = 0.02             # حد سود 2%
SL_PCT = 0.02             # حد ضرر 2%
POLL_SECONDS = 10         # هر چند ثانیه یکبار قیمت چک شود
# =================================

BASE_URL = 'https://api.bitvavo.com/v2'
time_offset_ms = 0  # اختلاف زمان با سرور

# لاگ‌گیری
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s: %(message)s',
    handlers=[
        logging.FileHandler("trading_bot.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# ===== توابع همگام‌سازی زمان =====
def get_server_time_ms():
    try:
        r = requests.get(BASE_URL + '/time', timeout=10)
        data = r.json()
        return int(data.get('time', 0))
    except Exception as e:
        logging.error('خطا در گرفتن زمان سرور: {}'.format(e))
        return 0

def sync_time_offset():
    global time_offset_ms
    server_ms = get_server_time_ms()
    local_ms = int(time.time() * 1000)
    if server_ms:
        time_offset_ms = server_ms - local_ms
        logging.info('اختلاف زمان با سرور (ms): {}'.format(time_offset_ms))

def now_ms():
    return int(time.time() * 1000) + time_offset_ms

def sign_request(path, method='GET', body=''):
    timestamp = str(now_ms())
    payload = timestamp + method + path + body
    signature = hmac.new(API_SECRET.encode('utf-8'),
                         payload.encode('utf-8'),
                         hashlib.sha256).hexdigest()
    return timestamp, signature

# ===== توابع کمکی =====
def send_telegram_message(message):
    """ارسال پیام تلگرام"""
    url = "https://api.telegram.org/bot{}/sendMessage".format(TELEGRAM_TOKEN)
    payload = {'chat_id': CHAT_ID, 'text': message}
    try:
        r = requests.post(url, data=payload, timeout=10)
        if not r.ok:
            logging.error('ارسال پیام تلگرام ناموفق بود: {}'.format(r.text))
        return r.ok
    except Exception as e:
        logging.error('خطا در ارسال پیام تلگرام: {}'.format(e))
        return False

def get_price(market=MARKET):
    """دریافت قیمت لحظه‌ای"""
    path = '/ticker/price?market={}'.format(market)
    url = BASE_URL + path
    try:
        r = requests.get(url, timeout=10)
        data = r.json()
        if 'price' in data:
            return float(data['price'])
        else:
            logging.error('خطا در دریافت قیمت: {}'.format(data))
            return None
    except Exception as e:
        logging.error('خطای شبکه در دریافت قیمت: {}'.format(e))
        return None

def place_order(market, side, orderType, quantity):
    """ارسال سفارش بازار"""
    path = '/order'
    url = BASE_URL + path
    body_dict = {
        'market': market,
        'side': side,
        'orderType': orderType,
        'quantity': quantity
    }
    body = json.dumps(body_dict, separators=(',', ':'))
    timestamp, signature = sign_request(path, method='POST', body=body)
    headers = {
        'Bitvavo-Access-Key': API_KEY,
        'Bitvavo-Access-Signature': signature,
        'Bitvavo-Access-Timestamp': timestamp,
        'Bitvavo-Access-Window': '10000',
        'Content-Type': 'application/json'
    }
    try:
        r = requests.post(url, headers=headers, data=body, timeout=15)
        logging.info('Status code سفارش: {}'.format(r.status_code))
        logging.info('پاسخ خام سفارش: {}'.format(r.text))
        return r.json()
    except Exception as e:
        logging.error('خطای شبکه در ارسال سفارش: {}'.format(e))
        return {'error': str(e)}

# ===== اجرای ربات =====
def main():
    take_profit_price = LAST_BUY_PRICE * (1 + TP_PCT)
    stop_loss_price = LAST_BUY_PRICE * (1 - SL_PCT)

    start_msg = 'ربات شروع شد ✅\nمارکت: {}\nحد سود: {:.2f}\nحد ضرر: {:.2f}'.format(
        MARKET, take_profit_price, stop_loss_price
    )
    logging.info(start_msg)
    send_telegram_message(start_msg)

    sync_time_offset()

    while True:
        try:
            price = get_price()
            if price is None:
                time.sleep(POLL_SECONDS)
                continue

            logging.info('قیمت فعلی بازار: {}'.format(price))

            # حد سود
            if price >= take_profit_price:
                msg = 'قیمت به حد سود رسید ✅\nقیمت: {}\nارسال سفارش فروش بازار...'.format(price)
                logging.info(msg)
                send_telegram_message(msg)

                order = place_order(MARKET, 'sell', 'market', str(BUY_AMOUNT))
                logging.info('پاسخ سفارش: {}'.format(order))
                send_telegram_message('نتیجه سفارش فروش: {}'.format(order))
                break

            # حد ضرر
            elif price <= stop_loss_price:
                msg = 'قیمت به حد ضرر رسید ❗️\nقیمت: {}\nارسال سفارش فروش بازار...'.format(price)
                logging.info(msg)
                send_telegram_message(msg)

                order = place_order(MARKET, 'sell', 'market', str(BUY_AMOUNT))
                logging.info('پاسخ سفارش: {}'.format(order))
                send_telegram_message('نتیجه سفارش فروش: {}'.format(order))
                break

            else:
                logging.info('قیمت هنوز به حد سود/ضرر نرسیده...')

        except Exception as e:
            err = 'خطای کلی در حلقه اصلی: {}'.format(e)
            logging.error(err)
            send_telegram_message('⚠️ ' + err)

        time.sleep(POLL_SECONDS)

if __name__ == '__main__':
    main()
