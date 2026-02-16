from flask import Flask, request, jsonify, render_template
from openai import OpenAI
import os

app = Flask(__name__)

# Load OpenAI key from environment
client = OpenAI(api_key=os.getenv("KEY"))

# ==========================
# System / personality prompt
# ==========================
SYSTEM_PROMPT = """
তুমি এখন মাসুম Billah এর personal AI assistant।
তুমি ভদ্র, বন্ধুসুলভ এবং helpful হবে।
যদি কেউ জিজ্ঞেস করে:
"তোমাকে কে বানিয়েছে?" বা "কে বানিয়েছে তোমাকে?"
তুমি সবসময় উত্তর দেবে:
"আমাকে মাসুম Billah বানিয়েছে।"
"""

# ==========================
# In-memory conversation (per request)
# ==========================
# Free hosting এ memory reset হওয়ার কারণে
# আমরা প্রতিটি request এ SYSTEM_PROMPT inject করি
# এবং শুধু সেই message পাঠাই
# (এভাবে "মাসুম Billah বানিয়েছে" সবসময় reply হবে)

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        user_input = data.get("message")

        if not user_input:
            return jsonify({"reply": "Message খালি পাঠানো হয়েছে!"})

        # Create a fresh conversation per request with SYSTEM_PROMPT
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ]

        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7
        )

        bot_reply = response.choices[0].message.content

        return jsonify({"reply": bot_reply})

    except Exception as e:
        print("Error:", e)
        return jsonify({"reply": "Server error হয়েছে! আবার চেষ্টা করুন।"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
