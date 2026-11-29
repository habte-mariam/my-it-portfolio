import os
import time
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
BUCKET_NAME = "resumes"

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("ስህተት: SUPABASE_URL ወይም SUPABASE_KEY በ .env ውስጥ አልተገኙም! ❌")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def upload_to_supabase(file):
    """CV PDF ፋይልን ወደ Supabase Storage እና Database የሚጭን"""
    if file and file.filename.lower().endswith('.pdf'):
        file_path = "habtie_resume.pdf"
        file_content = file.read()
        try:
            try:
                supabase.storage.from_(BUCKET_NAME).remove([file_path])
            except Exception:
                pass
            supabase.storage.from_(BUCKET_NAME).upload(
                path=file_path,
                file=file_content,
                file_options={"content-type": "application/pdf", "upsert": "true"}
            )
            public_url = f"{supabase.storage.from_(BUCKET_NAME).get_public_url(file_path)}?v={int(time.time())}"
            supabase.table("cv_metadata").upsert({
                "id": 1,
                "file_name": file_path,
                "file_url": public_url,
            }).execute()
            return True, "CV በተሳካ ሁኔታ ተጭኗል! ✅"
        except Exception as e:
            return False, f"ስህተት ተፈጥሯል፡ {str(e)}"
    return False, "እባክህ PDF ፋይል ብቻ ተጠቀም! ❌"


def upload_profile_photo(file):
    """የፕሮፋይል ፎቶን በቀጥታ ወደ Supabase Storage የሚጭንና Realtime የሚያዘምን"""
    allowed_types = {'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp'}
    if not file or file.mimetype not in allowed_types:
        return False, "እባክህ ትክክለኛ ፎቶ (JPG, PNG, ወይም WEBP) ብቻ ምረጥ! ❌"

    ext = allowed_types[file.mimetype]
    file_path = f"profile/habtie_profile.{ext}"
    file_content = file.read()

    try:
        try:
            supabase.storage.from_(BUCKET_NAME).remove([
                "profile/habtie_profile.jpg",
                "profile/habtie_profile.png",
                "profile/habtie_profile.webp"
            ])
        except Exception:
            pass

        supabase.storage.from_(BUCKET_NAME).upload(
            path=file_path,
            file=file_content,
            file_options={"content-type": file.mimetype, "upsert": "true"}
        )

        base_url = supabase.storage.from_(BUCKET_NAME).get_public_url(file_path)
        realtime_url = f"{base_url}?v={int(time.time())}"

        existing = supabase.table("about_me").select("content").eq("id", 1).execute()
        current_content = existing.data[0].get("content", "") if existing.data else ""

        supabase.table("about_me").upsert({
            "id": 1,
            "content": current_content,
            "image_url": realtime_url
        }).execute()

        return True, "የፕሮፋይል ፎቶህ በቀጥታ ተቀይሯል! ✅"
    except Exception as e:
        return False, f"ፎቶውን መጫን አልተቻለም፡ {str(e)}"


def upload_generic_image(file, folder="general", prefix="img"):
    """የፕሮጀክት ወይም የሰርተፊኬት ፎቶን ወደ Supabase Storage ጭኖ Public URL የሚመልስ"""
    allowed_types = {
        'image/jpeg': 'jpg',
        'image/png': 'png',
        'image/webp': 'webp',
        'image/gif': 'gif'
    }
    if not file or not file.filename:
        return None, None

    mimetype = (file.mimetype or "").lower()
    ext = allowed_types.get(mimetype)
    if not ext and '.' in file.filename:
        raw_ext = file.filename.rsplit('.', 1)[1].lower()
        if raw_ext in ['jpg', 'jpeg', 'png', 'webp', 'gif']:
            ext = 'jpg' if raw_ext == 'jpeg' else raw_ext
            mimetype = f"image/{'jpeg' if ext == 'jpg' else ext}"

    if not ext:
        return None, "እባክህ ትክክለኛ ፎቶ (JPG, PNG, WEBP, GIF) ብቻ ምረጥ! ❌"

    unique_name = f"{prefix}_{int(time.time() * 1000)}.{ext}"
    file_path = f"{folder}/{unique_name}"
    file_content = file.read()

    try:
        supabase.storage.from_(BUCKET_NAME).upload(
            path=file_path,
            file=file_content,
            file_options={"content-type": mimetype, "upsert": "true"}
        )
        base_url = supabase.storage.from_(BUCKET_NAME).get_public_url(file_path)
        realtime_url = f"{base_url}?v={int(time.time())}"
        return realtime_url, None
    except Exception as e:
        return None, f"ፎቶውን መጫን አልተቻለም፡ {str(e)}"


def delete_from_supabase():
    """CV ፋይልን ከ Supabase የሚያጠፋ"""
    file_path = "habtie_resume.pdf"
    try:
        try:
            supabase.storage.from_(BUCKET_NAME).remove([file_path])
        except Exception:
            pass
        supabase.table("cv_metadata").delete().eq("id", 1).execute()
        return True, "Resume በተሳካ ሁኔታ ተሰርዟል! 🗑️"
    except Exception as e:
        return False, f"ስህተት፡ {str(e)}"


def get_cv_url():
    """የአሁኑን የ Resume URL ከ Database የሚያመጣ"""
    try:
        response = supabase.table("cv_metadata").select("file_url").eq("id", 1).execute()
        if response.data:
            return response.data[0]['file_url']
        return "#"
    except Exception:
        return "#"