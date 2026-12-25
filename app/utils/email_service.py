import os
import smtplib

from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

GMAIL_USER = os.environ["GMAIL_USER"]
GMAIL_APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]

def send_email(to_address, subject, html):
    msg = EmailMessage()

    msg["Subject"] = subject
    msg["From"] = GMAIL_USER
    msg["To"] = to_address

    msg.set_content("Please enable HTML to view this email.")
    msg.add_alternative(html, subtype="html")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        smtp.send_message(msg)


def send_otp_email(email, code, purpose):
    subject = f"{purpose} Verification Code"

    html = f"""
    <h1>Smakjit</h1>
    <h2>Your verification code</h2>
    <p>Your code is:</p>
    <h1>{code}</h1>
    <p>This code expires in 10 minutes.</p>
    <p>If you did not request this, ignore this email.</p>
    """

    send_email(email, subject, html)