from flask import Flask, request, jsonify, render_template
from gtts import gTTS
from pymongo import MongoClient
import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv
import os, tempfile, datetime

load_dotenv()
app = Flask(__name__)

# MongoDB
client = MongoClient(os.getenv("MONGO_URI"))
db = client["audify"]
conversions = db["conversions"]

# Cloudinary
cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET")
)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/convert", methods=["POST"])
def convert():
    data = request.json
    text = data.get("text", "")
    if not text:
        return jsonify({"error": "No text provided"}), 400

    tts = gTTS(text=text, lang="en")
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        tts.save(tmp.name)
        tmp_path = tmp.name

    result = cloudinary.uploader.upload(tmp_path, resource_type="video")
    audio_url = result["secure_url"]
    os.remove(tmp_path)

    conversions.insert_one({
        "text": text,
        "audio_url": audio_url,
        "created_at": datetime.datetime.utcnow()
    })

    return jsonify({"audio_url": audio_url})

if __name__ == "__main__":
    app.run(debug=True)