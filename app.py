from flask import Flask, render_template, request, redirect, url_for, flash
import os
import requests
from dotenv import load_dotenv
from supabase import create_client, Client
from flask_mail import Mail, Message

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "habtie_default_key")

# --- Flask-Mail Configuration ---
app.config.update(
    MAIL_SERVER='smtp.gmail.com',
    MAIL_PORT=587,
    MAIL_USE_TLS=True,
    MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD")
)
mail = Mail(app)

# --- Supabase Connection ---
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(
    SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None


def get_user_location():
    forwarded = request.headers.get("X-Forwarded-For")
    user_ip = forwarded.split(',')[0] if forwarded else request.remote_addr
    if user_ip in ["127.0.0.1", "localhost"]:
        return "Localhost, Ethiopia", user_ip
    try:
        geo_data = requests.get(
            f"http://ip-api.com/json/{user_ip}", timeout=1.5).json()
        if geo_data.get('status') == 'success':
            return f"{geo_data.get('city')}, {geo_data.get('country')}", user_ip
    except:
        pass
    return "Unknown Location", user_ip

# --- Home Page ---


@app.route('/')
def home():
    location, ip = get_user_location()
    data = {"experiences": [], "projects": [], "education": [], "education_certs": [],
            "services": [], "stats": {}, "about": {}, "tech_bites": []}

    if supabase:
        try:
            supabase.table("visits").insert(
                {"location": location, "ip": ip}).execute()

            data["experiences"] = supabase.table("experience").select(
                "*").order("id", desc=True).execute().data
            data["projects"] = supabase.table("projects").select(
                "*").order("id", desc=True).execute().data
            data["education"] = supabase.table("education").select(
                "*").order("id", desc=True).execute().data
            data["education_certs"] = supabase.table("education_certs").select(
                "*").order("id", desc=True).execute().data
            data["services"] = supabase.table(
                "services").select("*").execute().data
            data["tech_bites"] = supabase.table(
                "tech_bites").select("*").execute().data

            stats_res = supabase.table("stats").select(
                "*").eq("id", 1).execute()
            if stats_res.data:
                data["stats"] = stats_res.data[0]

            about_res = supabase.table("about_me").select(
                "*").eq("id", 1).execute()
            if about_res.data:
                data["about"] = about_res.data[0]

        except Exception as e:
            print(f"DB Error: {e}")

    return render_template('index.html', **data)

# --- Admin Dashboard ---


@app.route('/admin-habtie-2026')
def admin_dashboard():
    if not supabase:
        return "Supabase Connection Missing!"

    visits = supabase.table("visits").select(
        "*").order("created_at", desc=True).limit(50).execute().data
    exps = supabase.table("experience").select(
        "*").order("id", desc=True).execute().data
    projs = supabase.table("projects").select(
        "*").order("id", desc=True).execute().data
    edu = supabase.table("education").select(
        "*").order("id", desc=True).execute().data
    certs = supabase.table("education_certs").select(
        "*").order("id", desc=True).execute().data
    servs = supabase.table("services").select("*").execute().data
    stats = supabase.table("stats").select("*").eq("id", 1).execute().data
    about = supabase.table("about_me").select("*").eq("id", 1).execute().data
    bites = supabase.table("tech_bites").select("*").execute().data

    count_res = supabase.table("visits").select("id", count="exact").execute()
    count = count_res.count if count_res.count is not None else 0

    return render_template('admin.html', visits=visits, experiences=exps, projects=projs,
                           education=edu, certs=certs, services=servs, tech_bites=bites,
                           current_stats=stats[0] if stats else None,
                           about=about[0] if about else None, count=count)

# --- 1. Update Stats & About (Upsert ተጨምሯል ✅) ---


@app.route('/admin/update_stats', methods=['POST'])
def update_stats():
    data = {
        "id": 1,
        "exp_years": request.form.get('exp_years'),
        "projects_count": request.form.get('projects_count'),
        "certs_count": request.form.get('certs_count')
    }
    supabase.table("stats").upsert(data).execute()
    flash("Stats Updated!", "success")
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/update_about', methods=['POST'])
def update_about():
    data = {
        "id": 1,
        "content": request.form.get('content'),
        "image_url": request.form.get('image_url')  # በ Schemaህ መሰረት ተጨምሯል
    }
    supabase.table("about_me").upsert(data).execute()
    flash("Bio and Profile Photo Updated!", "success")
    return redirect(url_for('admin_dashboard'))

# --- 2. Add Entry (Dynamic Routing) ---


@app.route('/admin/add_<table_name>', methods=['POST'])
def add_entry(table_name):
    data = request.form.to_dict()
    # ትክክለኛውን ሰንጠረዥ ለመምረጥ (ለምሳሌ education vs education_certs)
    target_table = table_name
    if table_name == "education" and request.form.get('type') == "Certificate":
        target_table = "education_certs"

    supabase.table(target_table).insert(data).execute()
    flash(f"New {target_table} added!", "success")
    return redirect(url_for('admin_dashboard'))

# --- 3. Delete Entry ---


@app.route('/admin/delete/<table_name>/<int:id>')
def delete_entry(table_name, id):
    supabase.table(table_name).delete().eq("id", id).execute()
    flash(f"Deleted from {table_name}!", "success")
    return redirect(url_for('admin_dashboard'))

# --- 4. Send Message ---


@app.route('/send_message', methods=['POST'])
def send_message():
    data = {
        "name": request.form.get('name'),
        "email": request.form.get('email'),
        "message": request.form.get('message'),
        "location": get_user_location()[0]
    }
    try:
        supabase.table("messages").insert(data).execute()
        msg = Message(subject=f"New Portfolio Message: {data['name']}",
                      sender=app.config['MAIL_USERNAME'],
                      recipients=[app.config['MAIL_USERNAME']],
                      body=f"From: {data['name']} ({data['email']})\n\n{data['message']}")
        mail.send(msg)
    except Exception as e:
        print(f"Email Error: {e}")

    flash("Message sent successfully!", "success")
    return redirect(url_for('home'))


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
