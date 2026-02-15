import os
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# ─── Configuration ───────────────────────────────────────────────
RECEIVER_EMAIL = "gaffarofficial3018@gmail.com"

# Set these environment variables before running:
#   set GMAIL_APP_PASSWORD=your_app_password
SENDER_EMAIL = os.environ.get("GMAIL_SENDER", RECEIVER_EMAIL)
GMAIL_APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD", "")

MESSAGES_FILE = os.path.join(os.path.dirname(__file__), "messages.json")


def save_message(name, email, subject, message):
    """Persist every message locally as a safety net."""
    entry = {
        "name": name,
        "email": email,
        "subject": subject,
        "message": message,
        "timestamp": datetime.now().isoformat(),
    }
    messages = []
    if os.path.exists(MESSAGES_FILE):
        with open(MESSAGES_FILE, "r", encoding="utf-8") as f:
            messages = json.load(f)
    messages.append(entry)
    with open(MESSAGES_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, indent=2, ensure_ascii=False)


def send_email(name, email, subject, body):
    """Send the contact-form message to your Gmail via SMTP."""
    if not GMAIL_APP_PASSWORD:
        print("WARNING: GMAIL_APP_PASSWORD not set -- skipping email, message saved locally.")
        return False

    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECEIVER_EMAIL
    msg["Subject"] = f"Portfolio Contact: {subject}"

    html = f"""\
    <h2>New message from your portfolio</h2>
    <p><strong>Name:</strong> {name}</p>
    <p><strong>Email:</strong> {email}</p>
    <p><strong>Subject:</strong> {subject}</p>
    <hr>
    <p>{body}</p>
    """
    msg.attach(MIMEText(html, "html"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(SENDER_EMAIL, GMAIL_APP_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False


# ─── Routes ──────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/contact", methods=["POST"])
def contact():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    subject = request.form.get("subject", "").strip()
    message = request.form.get("message", "").strip()

    # Always save locally
    save_message(name, email, subject, message)

    # Try to email
    emailed = send_email(name, email, subject, message)

    return render_template("thankyou.html", name=name, emailed=emailed)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
