import yagmail

def send_email_with_attachment(receiver_email, subject, body, attachment_path):
    # Replace with your Gmail credentials
    sender_email = "your_email@gmail.com"
    app_password = "your_app_password_here"  # NOT your Gmail password

    try:
        yag = yagmail.SMTP(sender_email, app_password)
        yag.send(
            to=receiver_email,
            subject=subject,
            contents=body,
            attachments=attachment_path
        )
        print(f"✅ Email sent successfully to {receiver_email}")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
