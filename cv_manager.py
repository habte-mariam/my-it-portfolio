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
            supabase.storage.from_(BUCKET_NAME).remove([file_path])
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
        # የድሮ ፎቶዎችን (jpg/png/webp) ማጽዳት
        supabase.storage.from_(BUCKET_NAME).remove([
            "profile/habtie_profile.jpg",
            "profile/habtie_profile.png",
            "profile/habtie_profile.webp"
        ])

        # አዲሱን ፎቶ መጫን
        supabase.storage.from_(BUCKET_NAME).upload(
            path=file_path,
            file=file_content,
            file_options={"content-type": file.mimetype, "upsert": "true"}
        )

        # Cache-busting timestamp ያለው Public URL ማግኘት (ወዲያውኑ እንዲቀየር)
        base_url = supabase.storage.from_(BUCKET_NAME).get_public_url(file_path)
        realtime_url = f"{base_url}?v={int(time.time())}"

        # about_me ቴብል ውስጥ image_url-ን ማዘመን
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


def delete_from_supabase():
    """CV ፋይልን ከ Supabase የሚያጠፋ"""
    file_path = "habtie_resume.pdf"
    try:
        supabase.storage.from_(BUCKET_NAME).remove([file_path])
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