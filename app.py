import os
from flask import Flask, render_template, request, flash, redirect, url_for
from dotenv import load_dotenv
from supabase import create_client, Client

# 1. አካባቢን ማዘጋጀት (Environment Setup)
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "habtie_default_key")

# 2. Supabase ግንኙነት
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# መረጃዎቹ መኖራቸውን ማረጋገጥ
if not SUPABASE_URL or not SUPABASE_KEY:
    print("ማስጠንቀቂያ: Supabase URL ወይም Key አልተገኘም! .env ፋይልህን አረጋግጥ።")
else:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# 3. የዌብሳይቱ ክፍሎች (Routes)


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/send_message', methods=['POST'])
def send_message():
    if request.method == 'POST':
        # ከፎርሙ መረጃ መቀበል
        full_name = request.form.get('name')
        email_address = request.form.get('email')
        user_message = request.form.get('message')

        # ዳታውን ማዘጋጀት
        payload = {
            "name": full_name,
            "email": email_address,
            "message": user_message
        }

        try:
            # ወደ Supabase መላክ
            supabase.table("messages").insert(payload).execute()
            flash("Message sent successfully! Thank you for your message.", "success")
        except Exception as e:
            print(f"Error: {e}")
            flash("Cannot send message. Please try again.", "danger")

        return redirect(url_for('home'))


# 4. አፑን ማስነሳት
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
