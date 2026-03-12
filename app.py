from itertools import count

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
            # 1. ጉብኝቱን መመዝገብ
            supabase.table("visits").insert(
                {"location": location, "ip": ip}).execute()

            # 2. ዳታዎችን መሳብ
            data["experiences"] = supabase.table("experience").select(
                "*").order("id", desc=True).execute().data or []
            data["projects"] = supabase.table("projects").select(
                "*").order("id", desc=True).execute().data or []
            data["education"] = supabase.table("education").select(
                "*").order("id", desc=True).execute().data or []
            data["education_certs"] = supabase.table("education_certs").select(
                "*").order("id", desc=True).execute().data or []
            data["services"] = supabase.table(
                "services").select("*").execute().data or []
            data["tech_bites"] = supabase.table(
                "tech_bites").select("*").execute().data or []

            # 3. አውቶማቲክ ስታቲስቲክስ (Automatic Stats)
            # በእጅ ከሚገባው ይልቅ የሰንጠረዦቹን ብዛት በመቁጠር ቁጥሩን እዚህ ጋር እናዘጋጃለን
            import datetime
            start_year = 2023  # ስራ የጀመርክበትን አመት እዚህ ጋር አስተካክል
            auto_exp = datetime.datetime.now().year - start_year

            data["stats"] = {
                "exp_years": f"{auto_exp}+",
                "projects_count": f"{len(data['projects'])}+",
                "certs_count": f"{len(data['education_certs'])}+"
            }

            # 4. About Me መረጃ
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

    # 1. ሁሉንም ዳታዎች ሰብስብ
    visits_res = supabase.table("visits").select(
        "*").order("created_at", desc=True).execute()
    visits = visits_res.data if visits_res.data else []

    # የቪዚተሮቹን ብዛት እዚህ ጋር አስላ (ይህ ነው ለ 'count' የሚላከው)
    visit_count = len(visits)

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
    bites = supabase.table("tech_bites").select("*").execute().data

    about_res = supabase.table("about_me").select("*").eq("id", 1).execute()
    about_data = about_res.data[0] if about_res.data else None

    # 2. ለ template መረጃውን ላክ
    return render_template('admin.html',
                           visits=visits,
                           experiences=exps,
                           projects=projs,
                           education=edu,
                           certs=certs,
                           services=servs,
                           tech_bites=bites,
                           current_stats=stats[0] if stats else None,
                           about=about_data,
                           count=visit_count)  # አሁን ቁጥሩ በትክክል ይሄዳል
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
    target_table = table_name

    # የሰንጠረዥ ስም ማስተካከያ
    if table_name == "tech_bite":
        target_table = "tech_bites"
    elif table_name == "education" and request.form.get('type') == "Certificate":
        target_table = "education_certs"

    try:
        # ዳታውን ማስገባት
        supabase.table(target_table).insert(data).execute()
        flash(f"New {target_table} added!", "success")
    except Exception as e:
        # ስህተት ቢኖር ሰርቨሩ እንዳይቆም
        print(f"Error adding to {target_table}: {e}")
        flash(f"Error: {e}", "danger")

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/delete/<table_name>/<int:id>')
def delete_entry(table_name, id):
    supabase.table(table_name).delete().eq("id", id).execute()
    flash(f"Deleted from {table_name}!", "success")
    return redirect(url_for('admin_dashboard'))
# --- Edit Entry (መረጃውን ለማውጣት) ---


@app.route('/admin/edit/<table_name>/<int:id>')
def edit_entry(table_name, id):
    item = supabase.table(table_name).select(
        "*").eq("id", id).single().execute().data
    return render_template('edit.html', item=item, table_name=table_name)

# --- Save Changes (የተስተካከለውን ለመቀየር) ---


@app.route('/admin/save/<table_name>/<int:id>', methods=['POST'])
def save_entry(table_name, id):
    data = request.form.to_dict()
    try:
        # መረጃውን ማደስ
        supabase.table(table_name).update(data).eq("id", id).execute()
        flash(f"{table_name} updated successfully!", "success")
    except Exception as e:
        print(f"Error saving to {table_name}: {e}")
        flash(f"Update failed: {e}", "danger")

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
