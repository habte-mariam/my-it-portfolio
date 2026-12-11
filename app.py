import os
import datetime
from functools import wraps
import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mail import Mail, Message
from supabase import create_client, Client

from cv_manager import (
    delete_from_supabase,
    upload_to_supabase,
    get_cv_url,
    upload_profile_photo,
    upload_generic_image
)

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "habtie_default_key")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "HabtieAdmin2026!")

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


# --- Admin Login Decorator ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function


def get_user_location():
    forwarded = request.headers.get("X-Forwarded-For")
    user_ip = forwarded.split(',')[0].strip() if forwarded else request.remote_addr

    if user_ip in ["127.0.0.1", "localhost"]:
        return "Localhost, Ethiopia", user_ip

    vercel_city = request.headers.get("X-Vercel-IP-City")
    vercel_country = request.headers.get("X-Vercel-IP-Country")
    if vercel_city or vercel_country:
        return f"{vercel_city or 'Unknown'}, {vercel_country or 'Unknown'}", user_ip

    try:
        geo_data = requests.get(
            f"http://ip-api.com/json/{user_ip}", timeout=1.0).json()
        if geo_data.get('status') == 'success':
            return f"{geo_data.get('city')}, {geo_data.get('country')}", user_ip
    except Exception:
        pass
    return "Unknown Location", user_ip


def sort_by_pin_and_order(items):
   def safe_int(val):
       try:
           return int(val or 0)
       except (TypeError, ValueError):
           return 0
    result = sorted(items or [], key=lambda x: safe_int(x.get('id')), reverse=True)
    result = sorted(result, key=lambda x: safe_int(x.get('sort_order')))
    result = sorted(result, key=lambda x: bool(x.get('is_pinned')), reverse=True)
    return result


def _normalize_pin_and_order(data):
    """Form ላይ የሚመጡ is_pinned እና sort_order እሴቶችን ለ Database ያስተካክላል"""
    if "is_pinned" in data:
        val = str(data.get("is_pinned", "")).strip().lower()
        data["is_pinned"] = val in ("1", "true", "on", "yes")
    elif request.method == "POST":
        data["is_pinned"] = False

    if "sort_order" in data:
        raw_order = data.get("sort_order")
        try:
            data["sort_order"] = int(raw_order) if raw_order not in (None, "") else 0
        except (ValueError, TypeError):
            data["sort_order"] = 0


def _process_uploaded_images(form_data, files_dict, folder):
    """በ Form ላይ የተላኩ ፎቶዎችን ወደ Supabase ጭኖ URL-ዎችን ወደ form_data ያስገባል"""
    single_file = files_dict.get('image_url_file')
    if single_file and single_file.filename:
        url, err = upload_generic_image(single_file, folder=folder, prefix="main")
        if err:
            return False, err
        if url:
            form_data['image_url'] = url

    for i in range(2, 13):
        key_file = f"image_url{i}_file"
        key_url = f"image_url{i}"
        g_file = files_dict.get(key_file)
        if g_file and g_file.filename:
            url, err = upload_generic_image(g_file, folder=folder, prefix=f"gallery_{i}")
            if err:
                return False, err
            if url:
                form_data[key_url] = url

    return True, None


# --- Public Portfolio Route ---
@app.route('/')
def home():
    location, ip = get_user_location()
    platform = request.user_agent.platform or "Unknown"
    language = request.accept_languages.best or "en"

    data = {
        "experiences": [], "projects": [], "education": [],
        "education_certs": [], "services": [], "stats": {},
        "about": {}, "tech_bites": [],
        "cv_url": "#"
    }

    if supabase:
        try:
            fetched_url = get_cv_url()
            if fetched_url and fetched_url != "#":
                data["cv_url"] = fetched_url

            try:
                supabase.table("visits").insert(
                    {"location": location, "ip": ip, "device_type": platform}).execute()
                supabase.table("visitor_insights").insert({
                    "city_location": location, "ip_address": ip,
                    "device_platform": platform, "browser_language": language
                }).execute()
            except Exception as e:
                print(f"Analytics Error: {e}")

            raw_experiences = supabase.table("experience").select("*").execute().data or []
            raw_projects = supabase.table("projects").select("*").execute().data or []
            raw_education = supabase.table("education").select("*").execute().data or []
            raw_certs = supabase.table("education_certs").select("*").execute().data or []

            data["experiences"] = sort_by_pin_and_order(raw_experiences)
            data["projects"] = sort_by_pin_and_order(raw_projects)
            data["education"] = sort_by_pin_and_order(raw_education)
            data["education_certs"] = sort_by_pin_and_order(raw_certs)

            data["services"] = supabase.table("services").select("*").execute().data or []
            data["tech_bites"] = supabase.table("tech_bites").select("*").execute().data or []

            stats_res = supabase.table("stats").select("*").eq("id", 1).execute()
            if stats_res.data:
                data["stats"] = stats_res.data[0]
            else:
                auto_exp = datetime.datetime.now().year - 2023
                data["stats"] = {
                    "exp_years": f"{auto_exp}+",
                    "projects_count": f"{len(data['projects'])}+",
                    "certs_count": f"{len(data['education_certs'])}+"
                }

            about_res = supabase.table("about_me").select("*").eq("id", 1).execute()
            if about_res.data:
                data["about"] = about_res.data[0]

        except Exception as e:
            print(f"Home Page Major Error: {e}")

    return render_template('index.html', **data)


# --- Admin Authentication ---
@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        password = request.form.get('password')
        if password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash("እንኳን በደህና መጡ!", "success")
            return redirect(url_for('admin_dashboard'))
        else:
            flash("የተሳሳተ የይለፍ ቃል (Password)! ❌", "danger")
    return render_template('login.html')


@app.route('/admin-logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash("ከ Admin ገጽ ወጥተዋል።", "success")
    return redirect(url_for('admin_login'))


# --- Admin Dashboard ---
@app.route('/admin-habtie-2026')
@login_required
def admin_dashboard():
    if not supabase:
        return "Supabase Connection Missing!"

    try:
        insights_res = supabase.table("visitor_insights").select(
            "*").order("created_at", desc=True).execute()
        insights_list = insights_res.data if insights_res.data else []

        visits_res = supabase.table("visits").select(
            "*").order("created_at", desc=True).limit(15).execute()
        visits_for_table = visits_res.data if visits_res.data else []

        visit_count = len(insights_list)
        mobile_count = sum(1 for v in insights_list if v.get('device_platform') and
                           ('iphone' in str(v['device_platform']).lower() or 'android' in str(v['device_platform']).lower()))
        desktop_count = visit_count - mobile_count

        exps = sort_by_pin_and_order(supabase.table("experience").select("*").execute().data)
        projs = sort_by_pin_and_order(supabase.table("projects").select("*").execute().data)
        edu = sort_by_pin_and_order(supabase.table("education").select("*").execute().data)
        certs = sort_by_pin_and_order(supabase.table("education_certs").select("*").execute().data)
        servs = supabase.table("services").select("*").execute().data
        stats = supabase.table("stats").select("*").eq("id", 1).execute().data
        bites = supabase.table("tech_bites").select("*").execute().data

        about_data = supabase.table("about_me").select("*").eq("id", 1).execute().data
        about_data = about_data[0] if about_data else None

        return render_template('admin.html',
                               visits=visits_for_table,
                               experiences=exps,
                               projects=projs,
                               education=(edu or []) + (certs or []),
                               certs=certs,
                               services=servs,
                               tech_bites=bites,
                               current_stats=stats[0] if stats else None,
                               about=about_data,
                               count=visit_count,
                               mobile=mobile_count,
                               desktop=desktop_count)
    except Exception as e:
        print(f"Admin Dashboard Error: {e}")
        return f"Error: {e}"


@app.route('/admin-analytics')
@login_required
def visitor_analytics():
    if not supabase:
        return "Supabase Connection Error", 500
    try:
        res = supabase.table("visitor_insights").select(
            "*").order("created_at", desc=True).execute()
        all_visits = res.data if res.data else []

        total_visits = len(all_visits)
        mobile_count = sum(1 for v in all_visits if v.get('device_platform') and
                           ('iphone' in str(v['device_platform']).lower() or 'android' in str(v['device_platform']).lower()))
        desktop_count = total_visits - mobile_count

        return render_template('visitor.html',
                               total=total_visits,
                               mobile=mobile_count,
                               desktop=desktop_count,
                               visits=all_visits[:15])
    except Exception as e:
        return f"Analytics Error: {e}"


# --- CV & Profile Photo Management ---
@app.route('/admin/upload_cv', methods=['POST'])
@login_required
def admin_upload_cv():
    if 'user_cv' not in request.files:
        flash("ፋይል አልተገኘም!", "danger")
        return redirect(url_for('admin_dashboard'))

    file = request.files['user_cv']
    if not file or file.filename == '':
       flash("No file selected!", "danger")
       return redirect(url_for('admin_dashboard'))
    success, message = upload_to_supabase(file)
    flash(message, "success" if success else "danger")
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/delete_cv')
@login_required
def admin_delete_cv():
    success, message = delete_from_supabase()
    flash(message, "success" if success else "danger")
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/update_stats', methods=['POST'])
@login_required
def update_stats():
    data = {
        "id": 1,
        "exp_years": request.form.get('exp_years'),
        "projects_count": request.form.get('projects_count'),
        "certs_count": request.form.get('certs_count')
    }
    supabase.table("stats").upsert(data).execute()
    flash("Stats Updated! ✅", "success")
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/update_about', methods=['POST'])
@login_required
def update_about():
    photo_file = request.files.get('profile_photo')
    if photo_file and photo_file.filename != '':
        success, msg = upload_profile_photo(photo_file)
        if not success:
            flash(msg, "danger")
            return redirect(url_for('admin_dashboard'))

    existing = supabase.table("about_me").select("image_url").eq("id", 1).execute()
    current_img = existing.data[0].get("image_url") if existing.data else request.form.get('image_url')

    data = {
        "id": 1,
        "content": request.form.get('content'),
        "image_url": current_img
    }
    supabase.table("about_me").upsert(data).execute()
    flash("Bio እና ፎቶ በተሳካ ሁኔታ ታድሰዋል! ✅", "success")
    return redirect(url_for('admin_dashboard'))


# --- CRUD Routes ---
@app.route('/admin/add_<table_name>', methods=['POST'])
@login_required
def add_entry(table_name):
    data = request.form.to_dict()
    target_table = table_name.replace('add_', '')

    if target_table in ["tech_bits", "tech_bite"]:
        target_table = "tech_bites"
    elif target_table == "education" and data.get('type') == "Certificate":
        target_table = "education_certs"
    elif target_table in ["services", "service"]:
        target_table = "services"
    elif target_table == "project":
        target_table = "projects"

    if target_table in ("experience", "projects", "education", "education_certs"):
        _normalize_pin_and_order(data)

    ok, err_msg = _process_uploaded_images(data, request.files, folder=target_table)
    if not ok:
        flash(err_msg, "danger")
        return redirect(url_for('admin_dashboard'))

    try:
        if 'id' in data and not data['id']:
            del data['id']
        for k in list(data.keys()):
            if k.startswith("image_url") and data[k] == "":
                del data[k]

        supabase.table(target_table).insert(data).execute()
        flash(f"በተሳካ ሁኔታ ወደ {target_table} ተጨምሯል! ✅", "success")
    except Exception as e:
        flash(f"ስህተት ተከስቷል፦ {e}", "danger")

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/delete/<table_name>/<int:id>')
@login_required
def delete_entry(table_name, id):
    target_table = table_name.replace('add_', '')
    table_map = {
       "certs": "education_certs",
       "project": "projects",
       "service": "services",
       "tech_bits": "tech_bites",
       "tech_bite": "tech_bites",
    }
    target_table = table_map.get(target_table, target_table)

    try:
       supabase.table(target_table).delete().eq("id", id).execute()
        flash("መረጃው ተሰርዟል! 🗑️", "success")
    except Exception as e:
        flash(f"Error: {e}", "danger")

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/edit/<table_name>/<int:id>')
@login_required
def edit_entry(table_name, id):
    target_table = "education_certs" if table_name in ("education_certs", "certs") else table_name

    try:
        res = supabase.table(target_table).select("*").eq("id", id).execute()
        item = res.data[0] if res.data else None

        # Certificates created via add_education are stored in education_certs
        if not item and target_table == "education":
            cert_res = supabase.table("education_certs").select("*").eq("id", id).execute()
            if cert_res.data:
                item = cert_res.data[0]
                target_table = "education_certs"

        if not item:
            flash("መረጃው አልተገኘም (Item not found).", "danger")
            return redirect(url_for('admin_dashboard'))

        return render_template('edit.html', item=item, table_name=target_table)
    except Exception as e:
        flash(f"Edit load error: {e}", "danger")
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/save/<table_name>/<int:id>', methods=['POST'])
@login_required
def save_entry(table_name, id):
    target_table = "education_certs" if table_name in ("education_certs", "certs") else table_name

    try:
        data = request.form.to_dict()
    
        if target_table in ("experience", "projects", "education", "education_certs"):
            _normalize_pin_and_order(data)
        
        ok, err_msg = _process_uploaded_images(data, request.files, folder=target_table)
        if not ok:
            flash(f"Image upload error: {err_msg}", "danger")
            return redirect(url_for('edit_entry', table_name=target_table, id=id))
        
        data.pop('id', None)
        data.pop('created_at', None)
        
        for k in list(data.keys()):
            if k.startswith("image_url") and data[k] == "":
                data[k] = None
        
        supabase.table(target_table).update(data).eq("id", id).execute()
        flash("Changes saved successfully!", "success")
        return redirect(url_for('admin_dashboard'))
    except Exception as e:
        flash(f"Save error: {e}", "danger")
        return redirect(url_for('edit_entry', table_name=target_table, id=id))

# --- Contact Form ---
@app.route('/send_message', methods=['POST'])
def send_message():
    data = {
        "name": request.form.get('name'),
        "email": request.form.get('email'),
        "message": request.form.get('message'),
        "location": get_user_location()[0]
    }
    if not supabase:
       flash("Database is not configured.", "danger")
       return redirect(url_for('home'))
    if not all((data.get(k) or "").strip() for k in ("name", "email", "message")):
       flash("Please fill in all required fields.", "danger")
       return redirect(url_for('home'))
    try:
        supabase.table("messages").insert(data).execute()
        flash("Message sent successfully!", "success")
        msg = Message(subject=f"New Portfolio Message: {data['name']}",
                      sender=app.config['MAIL_USERNAME'],
                      recipients=[app.config['MAIL_USERNAME']],
                      body=f"From: {data['name']} ({data['email']})\n\n{data['message']}")
        mail.send(msg)
    except Exception as e:
        print(f"Email Error: {e}")

    return redirect(url_for('home'))


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
