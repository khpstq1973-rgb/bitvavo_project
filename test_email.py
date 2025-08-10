import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

EMAIL_ADDRESS = "khpstq.1973@gmail.com"      # جیمیل خودت
EMAIL_PASSWORD = "qswmhepakdufxjpu"          # App Password که ساختی
TO_EMAIL = "khpstq.1973@gmail.com"           # گیرنده (خودت)

def send_email(subject, body):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = TO_EMAIL
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()

        print(f"📩 ایمیل ارسال شد: {subject}")
    except Exception as e:
        print(f"❌ خطا در ارسال ایمیل: {e}")

# اجرای تست
send_email("تست موفق 💌", "این یک ایمیل تستی از ربات تریدینگ شماست.")
