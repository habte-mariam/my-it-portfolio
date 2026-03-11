import os
import requests
from flask import Flask, render_template, request, flash, redirect, url_for
from dotenv import load_dotenv
from supabase import create_client, Client
from flask_mail import Mail, Message

# 1. አካባቢን ማዘጋጀት (Load Environment Variables)
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "habtie_default_key")

# --- Flask-Mail ኮንፊገሬሽን ---
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.getenv("MAIL_USERNAME")
app.config['MAIL_PASSWORD'] = os.getenv("MAIL_PASSWORD")

mail = Mail(app)

# 2. Supabase ግንኙነት
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("ማስጠንቀቂያ: Supabase URL ወይም Key አልተገኘም!")
    supabase = None
else:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# --- የግል ፈንክሽን ለ Geolocation ---


def get_user_location():
    # Vercel ላይ እውነተኛውን የጎብኝ IP ለማግኘት
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        user_ip = forwarded.split(',')[0]
    else:
        user_ip = request.remote_addr

    # IPው Localhost ከሆነ (127.0.0.1)
    if user_ip in ["127.0.0.1", "localhost"]:
        return "Localhost, Ethiopia", user_ip

    try:
        # Vercel እንዳይዘገይ Timeout 1.5 ሰከንድ አድርገነዋል
        geo_url = f"http://ip-api.com/json/{user_ip}"
        geo_data = requests.get(geo_url, timeout=1.5).json()

        if geo_data.get('status') == 'success':
            city = geo_data.get('city', 'Unknown City')
            country = geo_data.get('country', 'Unknown Country')
            return f"{city}, {country}", user_ip
        return "Unknown Location", user_ip
    except Exception as e:
        print(f"Location detection failed: {e}")
        return "Unknown Location", user_ip

# 3. የዌብሳይቱ ክፍሎች


@app.route('/')
def home():
    # ዌብሳይቱ በተከፈተ ቁጥር ጎብኝውን መመዝገብ
    location, ip = get_user_location()

    if supabase:
        try:
            # ዳታው እስኪገባ አፑ እንዳይቆም በ try-except ተይዟል
            supabase.table("visits").insert({
                "location": location,
                "ip": ip
            }).execute()
        except Exception as e:
            print(f"Visit log error: {e}")

    return render_template('index.html')


@app.route('/admin-habtie-2026')
def admin_dashboard():
    if not supabase:
        return "Supabase is not configured!"

    try:
        # ሁሉንም ጎብኝዎች ከነ ዝርዝራቸው ማምጣት
        response = supabase.table("visits").select(
            "*").order("created_at", desc=True).limit(100).execute()
        all_visits = response.data
        total_count = len(all_visits)

        return render_template('admin.html', visits=all_visits, count=total_count)
    except Exception as e:
        return f"Error loading dashboard: {e}"


@app.route('/send_message', methods=['POST'])
def send_message():
    if request.method == 'POST':
        full_name = request.form.get('name')
        email_address = request.form.get('email')
        user_message = request.form.get('message')

        location_info, _ = get_user_location()

        payload = {
            "name": full_name,
            "email": email_address,
            "message": user_message,
            "location": location_info
        }

        try:
            # ሀ. ወደ Supabase መላክ
            if supabase:
                supabase.table("messages").insert(payload).execute()

            # ለ. ወደ አንተ ኢሜይል መላክ
            msg = Message(
                subject=f"New Message from {full_name}",
                sender=app.config['MAIL_USERNAME'],
                recipients=[app.config['MAIL_USERNAME']],
                body=f"Name: {full_name}\nEmail: {email_address}\nLocation: {location_info}\n\nMessage:\n{user_message}"
            )
            mail.send(msg)

            flash("Message sent successfully!", "success")
        except Exception as e:
            print(f"Error: {e}")
            flash("System busy. Please try again later.", "danger")

        return redirect(url_for('home'))


# Vercel ለ Flask አፕሊኬሽን ይህንን ይፈልጋል
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
