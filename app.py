import os
import requests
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
app.config['MAIL_PASSWORD'] = os.getenv("MAIL_PASSWORD")

mail = Mail(app)

# 2. Supabase ግንኙነት
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("ማስጠንቀቂያ: Supabase URL ወይም Key አልተገኘም!")
else:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# --- የግል ፈንክሽን ለ Geolocation (ኮድ እንዳይደጋገም) ---


def get_user_location():
    try:
        if request.headers.getlist("X-Forwarded-For"):
            user_ip = request.headers.getlist("X-Forwarded-For")[0]
        else:
            user_ip = request.remote_addr

        geo_url = f"https://ipapi.co/{user_ip}/json/"
        geo_data = requests.get(geo_url, timeout=5).json()
        city = geo_data.get('city', 'Unknown City')
        country = geo_data.get('country_name', 'Unknown Country')
        return f"{city}, {country}", user_ip
    except:
        return "Unknown Location", "0.0.0.0"

# 3. የዌብሳይቱ ክፍሎች


@app.route('/')
def home():
    # ዌብሳይቱ በተከፈተ ቁጥር ጎብኝውን መመዝገብ
    location, ip = get_user_location()
    try:
        # 'visits' የሚባል ቴብል Supabase ላይ መኖር አለበት
        supabase.table("visits").insert(
            {"location": location, "ip": ip}).execute()
    except Exception as e:
        print(f"Visit log error: {e}")

    return render_template('index.html')


@app.route('/admin-habtie-2026')  # ይህንን ሊንክ አንተ ብቻ እወቀው
def admin_dashboard():
    try:
        # ሁሉንም ጎብኝዎች ከነ ዝርዝራቸው ማምጣት
        response = supabase.table("visits").select(
            "*").order("created_at", desc=True).execute()
        all_visits = response.data
        total_count = len(all_visits)

        return render_template('admin.html', visits=all_visits, count=total_count)
    except Exception as e:
        return f"Error: {e}"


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
            supabase.table("messages").insert(payload).execute()

            # ለ. ወደ አንተ ኢሜይል መላክ
            msg = Message(
                subject=f"New Message from {full_name} ({location_info})",
                sender=app.config['MAIL_USERNAME'],
                recipients=[app.config['MAIL_USERNAME']],
                body=f"Name: {full_name}\nEmail: {email_address}\nLocation: {location_info}\n\nMessage:\n{user_message}"
            )
            mail.send(msg)

            flash("Message sent successfully! Thank you.", "success")
        except Exception as e:
            print(f"Error: {e}")
            flash("System busy. Please try again later.", "danger")

        return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
