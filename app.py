import imaplib
import email
import re
import os
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

def get_apple_code(user_email, email_password):
    if "@gmail.com" in user_email.lower():
        imap_server = "imap.gmail.com"
    elif any(d in user_email.lower() for d in ["@hotmail.com", "@outlook.com", "@live.com"]):
        imap_server = "outlook.office365.com"
    else:
        imap_server = "imap.gmail.com"

    try:
        mail = imaplib.IMAP4_SSL(imap_server)
        mail.login(user_email, email_password)
        mail.select("inbox")

        status, messages = mail.search(None, '(FROM "apple.com")')
        mail_ids = messages[0].split()

        if mail_ids:
            latest_id = mail_ids[-1]
            status, data = mail.fetch(latest_id, "(RFC822)")
            raw_email = data[0][1]
            msg = email.message_from_bytes(raw_email)

            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body += part.get_payload(decode=True).decode(errors="ignore")
            else:
                body = msg.get_payload(decode=True).decode(errors="ignore")

            match = re.search(r"\b\d{6}\b", body)
            if match:
                return match.group(0)

        return None
    except Exception as e:
        print("Error:", e)
        return None

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/get-otp")
def fetch_otp():
    u = request.args.get("user", "")
    p = request.args.get("pass", "")
    
    code = get_apple_code(u, p)
    if code:
        return jsonify({"code": code})
    else:
        return jsonify({"code": "لم يصل الرمز بعد"}), 404

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)