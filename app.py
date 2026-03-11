import os
from flask import Flask, render_template, request, flash, redirect, url_for
from dotenv import load_dotenv
from supabase import create_client, Client
from flask_mail import Mail, Message

# 1. አካባቢን ማዘጋጀት
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "habtie_default_key")

# --- Flask-Mail ኮንፊገሬሽን ---
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.getenv("MAIL_USERNAME")
app.config['MAIL_PASSWORD'] = os.getenv(
    "MAIL_PASSWORD")  # ያወጣኸው ባለ 16 ፊደል App Password

mail = Mail(app)

# 2. Supabase ግንኙነት
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("ማስጠንቀቂያ: Supabase URL ወይም Key አልተገኘም!")
else:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# 3. የዌብሳይቱ ክፍሎች


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/send_message', methods=['POST'])
def send_message():
    if request.method == 'POST':
        full_name = request.form.get('name')
        email_address = request.form.get('email')
        user_message = request.form.get('message')

        payload = {
            "name": full_name,
            "email": email_address,
            "message": user_message
        }

        try:
            # ሀ. ወደ Supabase መላክ
            supabase.table("messages").insert(payload).execute()

            # ለ. ወደ አንተ ኢሜይል መላክ
            msg = Message(
                subject=f"New Portfolio Message from {full_name}",
                sender=app.config['MAIL_USERNAME'],
                # መልእክቱ እንዲመጣ የምትፈልግበት ኢሜይል
                recipients=[app.config['MAIL_USERNAME']],
                body=f"Name: {full_name}\nEmail: {email_address}\n\nMessage:\n{user_message}"
            )
            mail.send(msg)

            flash("Message sent successfully! Thank you.", "success")
        except Exception as e:
            print(f"Error: {e}")
            flash("System busy. Please try again later.", "danger")

        return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
