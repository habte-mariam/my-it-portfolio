from flask import request
import datetime

def log_visitor(supabase):
    try:
        # 1. መሰረታዊ መረጃዎችን መሳብ
        ip = request.headers.get('X-Forwarded-For', request.remote_addr)
        user_agent = request.headers.get('User-Agent')
        referrer = request.referrer or "Direct Visit"
        path = request.path
        
        # 2. የዲቫይስ አይነትን መለየት (በቀላሉ)
        device = "Mobile" if "Mobile" in user_agent else "Desktop"
        
        # 3. የሰዓት ክልል እና ቋንቋ (ከ Header)
        language = request.headers.get('Accept-Language', 'Unknown').split(',')[0]

        # 4. መረጃውን ወደ Supabase መላክ
        log_data = {
            "ip": ip,
            "user_agent": user_agent,
            "referrer": referrer,
            "path": path,
            "device_type": device,
            "language": language,
            "created_at": datetime.datetime.now().isoformat()
        }
        
        supabase.table("visits").insert(log_data).execute()
        return True
    except Exception as e:
        print(f"Logging Error: {e}")
        return False
