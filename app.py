from itertools import count
from visit_log import log_visitor

from flask import Flask, render_template, request, redirect, url_for, flash
from cv_manager import delete_from_supabase, upload_to_supabase, get_cv_url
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


@app.route('/')
def home():
    location, ip = get_user_location()

    platform = request.user_agent.platform or "Unknown"
    browser = request.user_agent.browser or "Unknown"
    language = request.accept_languages.best or "en"

    # መጀመሪያ cv_url ባዶ እንዳይሆን default እሴት እንስጠው
    data = {
        "experiences": [], "projects": [], "education": [],
        "education_certs": [], "services": [], "stats": {},
        "about": {}, "tech_bites": [],
        "cv_url": "#"
    }

    if supabase:
        try:
            # 1. መጀመሪያ CV URLን እናምጣ (ይህ ወሳኝ ነው)
            from cv_manager import get_cv_url
            fetched_url = get_cv_url()

            # URL ከመጣ እና "#" ካልሆነ ብቻ ዳታው ውስጥ እንክተተው
            if fetched_url and fetched_url != "#":
                data["cv_url"] = fetched_url
                print(f"✅ Success: CV URL found -> {fetched_url}")
            else:
                print("⚠️ Warning: CV URL is empty in Database")

            # 2. Analytics (ከተቻለ)
            try:
                supabase.table("visits").insert(
                    {"location": location, "ip": ip, "device_type": platform}).execute()
                supabase.table("visitor_insights").insert({
                    "city_location": location, "ip_address": ip,
                    "device_platform": platform, "browser_language": language
                }).execute()
            except Exception as e:
                print(f"Analytics Error: {e}")

            # 3. የፖርትፎሊዮ ዳታዎችን መሳብ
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

            # 4. Stats & About
            import datetime
            auto_exp = datetime.datetime.now().year - 2023
            data["stats"] = {
                "exp_years": f"{auto_exp}+",
                "projects_count": f"{len(data['projects'])}+",
                "certs_count": f"{len(data['education_certs'])}+"
            }
            about_res = supabase.table("about_me").select(
                "*").eq("id", 1).execute()
            if about_res.data:
                data["about"] = about_res.data[0]

        except Exception as e:
            print(f"🔴 Home Page Major Error: {e}")

    return render_template('index.html', **data)


@app.route('/admin/upload_cv', methods=['POST'])
def admin_upload_cv():
    if 'user_cv' not in request.files:
        flash("ፋይል አልተገኘም!", "error")
        return redirect(url_for('admin_dashboard'))

    file = request.files['user_cv']
    # የ cv_manager ፈንክሽንን እንጠራዋለን
    success, message = upload_to_supabase(file)

    flash(message, "success" if success else "error")
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/delete_cv')
def admin_delete_cv():
    # የ cv_manager ፈንክሽንን እንጠራዋለን
    success, message = delete_from_supabase()

    flash(message, "success" if success else "error")
    return redirect(url_for('admin_dashboard'))


@app.route('/')
def index():
    # ከ Supabase የ 'cv_metadata' ቴብልን እናነባለን
    # id = 1 የሆነውን ብቻ ነው የምንፈልገው
    response = supabase.table('cv_metadata').select(
        'file_url').eq('id', 1).execute()

    cv_url = None
    if response.data:
        cv_url = response.data[0].get('file_url')

    # ለ HTML ፋይሉ cv_url የሚለውን ዳታ እንልካለን
    return render_template('index.html', cv_url=cv_url)


@app.route('/admin-habtie-2026')
def admin_dashboard():
    if not supabase:
        return "Supabase Connection Missing!"

    try:
        # 1. የቪዚተር መረጃዎችን ከ visitor_insights ማምጣት (ለግራፍ/Chart)
        insights_res = supabase.table("visitor_insights").select(
            "*").order("created_at", desc=True).execute()
        insights_list = insights_res.data if insights_res.data else []

        # 2. የቪዚተር መረጃዎችን ከ visits ማምጣት (ለ Dashboard ሰንጠረዥ)
        visits_res = supabase.table("visits").select(
            "*").order("created_at", desc=True).limit(15).execute()
        visits_for_table = visits_res.data if visits_res.data else []

        # 3. ለግራፍ የሚሆን የዲቫይስ ቆጠራ (Logic)
        visit_count = len(insights_list)
        mobile_count = sum(1 for v in insights_list if v.get('device_platform') and
                           ('iPhone' in v['device_platform'] or 'Android' in v['device_platform']))
        desktop_count = visit_count - mobile_count

        # 4. ሌሎች የዳሽቦርድ መረጃዎች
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

        about_data = supabase.table("about_me").select(
            "*").eq("id", 1).execute().data
        about_data = about_data[0] if about_data else None

        return render_template('admin.html',
                               visits=visits_for_table,
                               experiences=exps,
                               projects=projs,
                               education=edu,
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
    # 1. ዳታውን መቀበል
    data = request.form.to_dict()

    # 2. የሰንጠረዥ ስም ማስተካከያ (Logic Mapping)
    # 'add_services' ከሆነ 'services' ይሆናል
    target_table = table_name.replace('add_', '')

    # ስሞቹን በትክክል ማዛመድ
    if target_table in ["tech_bits", "tech_bite", "tech_bits"]:
        target_table = "tech_bites"
    elif target_table == "education" and data.get('type') == "Certificate":
        target_table = "education_certs"
    elif target_table == "services" or target_table == "service":
        target_table = "services"
    elif target_table == "project":
        target_table = "projects"
    elif target_table == "experience":
        target_table = "experience"

    # ሌላ ካለ እዚህ ጋር ይቀጥላል...

    try:
        # 3. ለ Supabase የማይመቹ ዳታዎችን ማጽዳት (ለምሳሌ ባዶ ID ካለ)
        if 'id' in data and not data['id']:
            del data['id']

        # 4. ዳታውን ማስገባት
        supabase.table(target_table).insert(data).execute()
        flash(f"በተሳካ ሁኔታ ወደ {target_table} ተጨምሯል!", "success")

    except Exception as e:
        print(f"Error adding to {target_table}: {e}")
        flash(f"ስህተት ተከስቷል፦ {e}", "danger")

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/delete/<table_name>/<int:id>')
def delete_entry(table_name, id):
    # 1. የሰንጠረዥ ስሞችን ማስተካከል
    table_name = table_name.replace('add_', '')

    if table_name in ["tech_bits", "tech_bite", "service"]:  # 'service'ንም እዚህ ጨምረነዋል
        table_name = "tech_bites" if "tech" in table_name else "services"

    if table_name == "education":
        table_name = "education_certs"

    try:
        # 2. ትክክለኛው የ Supabase ስራ (Indentation ተስተካክሏል)
        supabase.table(table_name).delete().eq("id", id).execute()
        flash(f"Deleted from {table_name}!", "success")
    except Exception as e:
        print(f"Error deleting: {e}")
        flash(f"Error: {e}", "danger")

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
    # 'os' ሞጁል መጠራቱን እርግጠኛ ሁን (import os ከላይ መኖር አለበት)
    import os
    port = int(os.environ.get("PORT", 5000))
    # host='0.0.0.0' ስልኩም ሆነ ሌላ ኮምፒውተር በኔትወርክ እንዲያዩት ይፈቅዳል
    app.run(host='0.0.0.0', port=port, debug=True)
