import os
import smtplib
import ssl

from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def send_email(to_email:str,subject: str,body: str) -> None:

    sender = os.getenv("GMAIL_ADDRESS")
    app_password =  os.getenv("GMAIL_APP_PASSWORD")


    if not sender or not app_password :
        raise ValueError("Gmail credentials a missing in .env")

    message = EmailMessage()
    message["From"] = sender
    message["TO"] = to_email
    message["Subject"] = subject
    message.set_content(body)

    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(
        "smtp.gmail.com", \
        465, \
     context=context
    ) as smtp:

        smtp.login(sender,app_password)
        smtp.send_message(message)




