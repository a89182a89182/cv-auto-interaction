# botlib/notify.py
import smtplib
from email.mime.text import MIMEText
from email.header import Header

def send_gmail(gmail_user, app_password, to_email, subject, body):
    msg = MIMEText(body, "plain", "utf-8")
    msg["From"] = gmail_user
    msg["To"] = to_email
    msg["Subject"] = Header(subject, "utf-8")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(gmail_user, app_password.replace(" ", ""))
        smtp.sendmail(gmail_user, [to_email], msg.as_string())
