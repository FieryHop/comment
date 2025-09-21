import smtplib
import ssl
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client


class NotificationSender:
    def send(self, user: dict, message: str) -> bool:
        raise NotImplementedError


class EmailSender(NotificationSender):
    def __init__(self, smtp_server, port, login, password, from_email):
        self.smtp_server = smtp_server
        self.port = port
        self.login = login
        self.password = password
        self.from_email = from_email

    def send(self, user: dict, message: str) -> bool:
        try:
            to_email = user.get("email")
            if not to_email:
                return False

            msg = MIMEMultipart()
            msg["From"] = self.from_email
            msg["To"] = to_email
            msg["Subject"] = "Уведомление"

            msg.attach(MIMEText(message, "plain", "utf-8"))

            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(self.smtp_server, self.port, context=context) as server:
                server.login(self.login, self.password)
                server.sendmail(self.from_email, to_email, msg.as_string())

            print(f"Email отправлен на {to_email}")
            return True
        except Exception as e:
            print(f"Ошибка Email: {e}")
            return False


class SMSSender(NotificationSender):
    def __init__(self, account_sid, auth_token, from_phone):
        self.client = Client(account_sid, auth_token)
        self.from_phone = from_phone

    def send(self, user: dict, message: str) -> bool:
        try:
            to_phone = user.get("phone")
            if not to_phone:
                return False

            sms = self.client.messages.create(
                body=message,
                from_=self.from_phone,
                to=to_phone
            )

            print(f"SMS отправлено на {to_phone}, SID: {sms.sid}")
            return True
        except Exception as e:
            print(f"Ошибка SMS: {e}")
            return False


class TelegramSender(NotificationSender):
    def __init__(self, bot_token):
        self.bot_token = bot_token
        self.api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    def send(self, user: dict, message: str) -> bool:
        try:
            chat_id = user.get("telegram_id")
            if not chat_id:
                return False

            response = requests.post(self.api_url, data={
                "chat_id": chat_id,
                "text": message
            })

            if response.status_code == 200:
                print(f"Telegram отправлен пользователю {chat_id}")
                return True
            else:
                print(f"Ошибка Telegram: {response.text}")
                return False
        except Exception as e:
            print(f"Ошибка Telegram: {e}")
            return False


class NotificationService:
    def __init__(self, senders: list[NotificationSender]):
        self.senders = senders

    def notify(self, user: dict, message: str):
        for sender in self.senders:
            if sender.send(user, message):
                print("Уведомление доставлено\n")
                return True
            else:
                print("Пробуем следующий канал...")
        print("Не удалось доставить уведомление\n")
        return False


if __name__ == "__main__":
    # Данные пользователя
    user = {
        "email": "",
        "phone": "",
        "telegram_id": ""
    }

    # Конфиги
    SMTP_SERVER = ""
    SMTP_PORT = ""
    SMTP_LOGIN = ""
    SMTP_PASSWORD = ""
    EMAIL = ""

    TELEGRAM_BOT_TOKEN = ""

    TWILIO_SID = ""
    TWILIO_TOKEN = ""
    TWILIO_PHONE = ""

    service = NotificationService([
        EmailSender(SMTP_SERVER, SMTP_PORT, SMTP_LOGIN, SMTP_PASSWORD, EMAIL),
        SMSSender(TWILIO_SID, TWILIO_TOKEN, TWILIO_PHONE),
        TelegramSender(TELEGRAM_BOT_TOKEN)
    ])

    service.notify(user, "Привет! Это тестовое уведомление 🚀")