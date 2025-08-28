from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from snowflake_module_handler import SnowflakeHandler
import smtplib


def send_mail_notification(subject, body, file_paths: dict, recipients: str):
    # Setup the MIME
    message = MIMEMultipart()
    message["From"] = "data@ikhokha.com"
    message["To"] = recipients
    message["Subject"] = subject
    message.attach(MIMEText(body, "html"))

    snowflake_module = SnowflakeHandler.get_snowflake_module()
    credentials = snowflake_module.get_username_password("cred")

    try:
        for key, value in file_paths.items():
            attachment = MIMEApplication(value)
            attachment["Content-Disposition"] = 'attachment; filename="{}"'.format(key)
            message.attach(attachment)

        session = smtplib.SMTP("smtp.office365.com", 587)
        session.starttls()  # enable security
        session.login(credentials.username, credentials.password)

        session.sendmail("data@ikhokha.com", recipients.split(","), message.as_string())
        session.quit()
        return "Email sent successfully"
    except Exception as e:
        print(e)
        return "failed to send email"
