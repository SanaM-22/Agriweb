from flask import Flask, render_template, request, jsonify, redirect, url_for, session

import tensorflow as tf
import numpy as np
from PIL import Image
import google.generativeai as genai
from dotenv import load_dotenv
import os

app = Flask(__name__)
app.secret_key = "agri_secret_key"

# ================= ENV & GEMINI =================
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

chat_model = genai.GenerativeModel(
    model_name="gemini-2.5-flash-lite",
    system_instruction="""
    You are an agriculture assistant chatbot for farmers in India.
    - Simple language
    - Short answers
    - Bullet points
    - No chemical dosage
    """
)

# ================= ML MODEL =================
model = tf.keras.models.load_model("model/plant_disease_model.h5")
IMAGE_SIZE = 128

class_names = [
    'Apple___Apple_scab',
 'Apple___Black_rot',
 'Apple___Cedar_apple_rust',
 'Apple___healthy',
 'Blueberry___healthy',
 'Cherry_(including_sour)___Powdery_mildew',
 'Cherry_(including_sour)___healthy',
 'Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot',
 'Corn_(maize)___Common_rust_',
 'Corn_(maize)___Northern_Leaf_Blight',
 'Corn_(maize)___healthy',
 'Grape___Black_rot',
 'Grape___Esca_(Black_Measles)',
 'Grape___Leaf_blight_(Isariopsis_Leaf_Spot)',
 'Grape___healthy',
 'Orange___Haunglongbing_(Citrus_greening)',
 'Peach___Bacterial_spot',
 'Peach___healthy',
 'Pepper,_bell___Bacterial_spot',
 'Pepper,_bell___healthy',
 'Potato___Early_blight',
 'Potato___Late_blight',
 'Potato___healthy',
 'Raspberry___healthy',
 'Soybean___healthy',
 'Squash___Powdery_mildew',
 'Strawberry___Leaf_scorch',
 'Strawberry___healthy',
 'Tomato___Bacterial_spot',
 'Tomato___Early_blight',
 'Tomato___Late_blight',
 'Tomato___Leaf_Mold',
 'Tomato___Septoria_leaf_spot',
 'Tomato___Spider_mites Two-spotted_spider_mite',
 'Tomato___Target_Spot',
 'Tomato___Tomato_Yellow_Leaf_Curl_Virus',
 'Tomato___Tomato_mosaic_virus',
 'Tomato___healthy'
 ]

def preprocess_image(image):
    image = image.resize((IMAGE_SIZE, IMAGE_SIZE))
    image = np.array(image)
    image = np.expand_dims(image, axis=0)
    return image


# -------------------------
# AUTH ROUTES
# -------------------------

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if email == "admin" and password == "admin":
            session["admin"] = True
            return redirect("/admin-panel")
        else:
            return render_template("admin_login.html", error="Invalid credentials")

    return render_template("admin_login.html")


@app.route("/admin-panel")
def admin_panel():
    if not session.get("admin"):
        return redirect("/admin-login")
    return render_template("admin_panel.html")


@app.route("/admin-logout")
def admin_logout():
    session.pop("admin", None)
    return redirect("/govt_scheme")


@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/signup")
def signup():
    return render_template("signup.html")


@app.route("/firebase-login", methods=["POST"])
def firebase_login():
    data = request.get_json()
    username = data.get("username")

    session["user"] = username  # create session
    return jsonify({"status": "success"})


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# -------------------------
# PROTECTED ROUTES
# -------------------------

@app.route("/")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", user=session["user"])


@app.route("/weather")
def weather():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("weather.html")


@app.route("/marketplace")
def marketplace():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("marketplace.html")


@app.route("/calendar")
def calendar():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("calendar.html")

@app.route("/journal")
def journal():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("journal.html")


@app.route("/sales")
def sales():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("sales.html")


@app.route("/govt_scheme")
def govt_schemes():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("govt_scheme.html")


@app.route("/leaf-disease", methods=["GET", "POST"])
def leaf_disease():
    prediction = None
    if request.method == "POST":
        file = request.files["image"]
        image = Image.open(file).convert("RGB")
        processed = preprocess_image(image)
        preds = model.predict(processed)
        prediction = class_names[np.argmax(preds[0])]
    return render_template("leaf_disease.html", prediction=prediction)

@app.route("/chatbot")
def chatbot_page():
    return render_template("chatbot.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message")
    if not user_message:
        return jsonify({"reply": "Please ask a farming question."})

    response = chat_model.generate_content(user_message)
    return jsonify({"reply": response.text})

@app.route("/bill")
def bill():
    name = request.args.get("name")
    price = request.args.get("price")
    image = request.args.get("image")

    return render_template(
        "bill.html",
        name=name,
        price=float(price),
        image=image
    )

@app.route('/cart')
def cart():
    return render_template('cart.html')


@app.route('/profile')

def profile():
    return render_template('profile.html')

# -------------------------
# RUN APP
# -------------------------

if __name__ == "__main__":
    app.run(debug=True)

