import os
from dotenv import load_dotenv  # 1. ይሄ መጨመር አለበት
from supabase import create_client, Client

# 2. .env ፋይሉን እንዲያነብ ያደርገዋል
load_dotenv()

# Supabase Settings
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
BUCKET_NAME = "resumes"

# 3. ቁልፎቹ በትክክል መምጣታቸውን ለማረጋገጥ ትንሽ ቼክ
if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError(
        "ስህተት: SUPABASE_URL ወይም SUPABASE_KEY በ .env ውስጥ አልተገኙም! ❌")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def upload_to_supabase(file):
    """ፋይልን ወደ Supabase Storage እና Database የሚጭን ፈንክሽን"""
    if file and file.filename.endswith('.pdf'):
        file_path = "habtie_resume.pdf"
        # አስፈላጊ: ፋይሉን ለማንበብ .read() ከመጠቀምህ በፊት
        file_content = file.read()
        try:
            # 1. የድሮውን ማጥፋት (ካለ)
            supabase.storage.from_(BUCKET_NAME).remove([file_path])

            # 2. አዲሱን መጫን
            supabase.storage.from_(BUCKET_NAME).upload(
                path=file_path,
                file=file_content,
                file_options={
                    "content-type": "application/pdf",
                    "upsert": "true"
                }
            )

            # 3. URL ማግኘት
            public_url = supabase.storage.from_(
                BUCKET_NAME).get_public_url(file_path)

            # 4. Database ማዘመን
            supabase.table("cv_metadata").upsert({
                "id": 1,
                "file_name": file_path,
                "file_url": public_url,
            }).execute()

            return True, "CV በተሳካ ሁኔታ ተጭኗል! ✅"
        except Exception as e:
            return False, f"ስህተት ተፈጥሯል፡ {str(e)}"
    return False, "እባክህ PDF ፋይል ብቻ ተጠቀም! ❌"


def delete_from_supabase():
    """ፋይልን ከ Supabase የሚያጠፋ ፈንክሽን"""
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
        response = supabase.table("cv_metadata").select(
            "file_url").eq("id", 1).execute()
        if response.data:
            return response.data[0]['file_url']
        return "#"
    except Exception:
        return "#"
