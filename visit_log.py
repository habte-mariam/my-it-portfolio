from flask import request
import datetime


def log_visitor(supabase):
    try:
        # 1. መሰረታዊ መረጃዎችን መሳብ
        ip = request.headers.get('X-Forwarded-For', request.remote_addr)
        user_agent = request.headers.get('User-Agent')
        referrer = request.referrer or "Direct Visit"

        # 2. ከ Frontend (JavaScript) የሚላኩ መረጃዎችን መቀበል
        # (እነዚህን መረጃዎች በ AJAX/Fetch በኩል መቀበል እንችላለን)
        visitor_id = request.args.get('vid', 'Unknown')

        log_data = {
            "ip": ip,
            "browser_info": user_agent,
            "referrer_url": referrer,
            "visitor_id": visitor_id,
            "path": request.path,
            "created_at": datetime.datetime.now().isoformat()
        }

        # መረጃውን ማስገባትና የገባበትን ID መመለስ (በኋላ ለቆይታ ጊዜ ማደሻ እንዲሆን)
        response = supabase.table(
            "visitor_insights").insert(log_data).execute()
        return response.data[0]['id'] if response.data else None

    except Exception as e:
        print(f"Logging Error: {e}")
        return None
