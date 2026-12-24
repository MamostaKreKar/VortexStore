import json
import os
import random
import smtplib
from email.mime.text import MIMEText
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_FILE = 'database.json'

# ڕێکخستنی ئیمەیڵ بۆ ناردنی کۆد بە ڕاستی (ئەگەر دەتەوێت بە ڕاستی بنێردرێت)
EMAIL_SENDER = "your_email@gmail.com"
EMAIL_PASSWORD = "your_app_password"  # App Password ی Gmail

def load_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, 'w', encoding='utf-8') as f:
            json.dump({"users": {}, "codes": {}}, f)
    with open(DB_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def send_verification_email(to_email, code):
    """فەنکشنی ناردنی ئیمەیڵ"""
    subject = "کۆدی دڵنیایی ئەکاونت - Store"
    body = f"سڵاو!\n\nکۆدی دڵنیایی (Verification Code) بۆ دروستکردنی ئەکاونتەکەت بریتییە لە:\n\n{code}\n\nتکایە ئەم کۆدە بە هیچ کەسێک مەدە."
    msg = MIMEText(body, 'plain', 'utf-8')
    msg['Subject'] = subject
    msg['From'] = EMAIL_SENDER
    msg['To'] = to_email

    try:
        # ئەگەر ئیمەیڵ و پاسۆردەکەت دانەناوە، تەنها لە کۆنسۆڵ کۆدەکە پیشان دەدات بۆ تاقیکردنەوە
        if EMAIL_SENDER == "your_email@gmail.com":
            print(f"\n[DEMO MODE] کۆد بۆ {to_email}: {code}\n")
            return True
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as e:
        print("Error sending email:", e)
        return False

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/send-code', methods=['POST'])
def send_code():
    data = request.json
    email = data.get('email', '').strip().lower()
    if not email:
        return jsonify({"success": False, "message": "تکایە ئیمەیڵێکی دروست بنووسە"}), 400

    db = load_db()
    if email in db['users']:
        return jsonify({"success": False, "message": "ئەم ئیمەیڵە پێشتر تۆمارکراوە! تکایە بچۆ ژوورەوە."}), 400

    code = str(random.randint(100000, 999999))
    db['codes'][email] = code
    save_db(db)

    send_verification_email(email, code)
    # بۆ ئاسانکاری لە تاقیکردنەوە، کۆدەکەش لە ڕیسپۆنسدا دەنێردرێتەوە تا لە سەرەوە بیبینیت ئەگەر SMTP دابنەیت دەتوانیت بیسڕیتەوە
    return jsonify({
        "success": True, 
        "message": "کۆدی 6 ژمارەیی نێردرا بۆ ئیمەیڵەکەت!",
        "demo_code": code if EMAIL_SENDER == "your_email@gmail.com" else None
    })

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    code = data.get('code', '').strip()

    db = load_db()
    if db['codes'].get(email) != code:
        return jsonify({"success": False, "message": "کۆدی دڵنیایی هەڵەیە!"}), 400

    db['users'][email] = {"name": name, "email": email, "password": password}
    del db['codes'][email]
    save_db(db)

    return jsonify({
        "success": True,
        "message": "ئەکاونتەکەت بە سەرکەوتوویی دروستکرا!",
        "user": {"name": name, "email": email}
    })

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    db = load_db()
    user = db['users'].get(email)
    if not user or user['password'] != password:
        return jsonify({"success": False, "message": "ئیمەیڵ یان پاسۆرد هەڵەیە!"}), 401

    return jsonify({
        "success": True,
        "message": "بەخێربێیتەوە!",
        "user": {"name": user['name'], "email": user['email']}
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
