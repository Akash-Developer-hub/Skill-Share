from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from datetime import datetime
import json
import os
import random
from dotenv import load_dotenv
import google.generativeai as genai
from pymongo import MongoClient
import hashlib

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = "1234@"

# Configure Gemini AI
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if GEMINI_API_KEY and GEMINI_API_KEY != 'your_gemini_api_key_here':
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
else:
    model = None
    print("Warning: Gemini API key not configured. AI features will be disabled.")

# Configure MongoDB
MONGODB_CONNECTION = os.getenv('MONGODB_CONNECTION_STRING', 'mongodb://localhost:27017/')
DATABASE_NAME = os.getenv('DATABASE_NAME', 'skillshare_learning')

try:
    mongo_client = MongoClient(MONGODB_CONNECTION)
    db = mongo_client[DATABASE_NAME]
    # Test connection
    mongo_client.admin.command('ping')
    print("Successfully connected to MongoDB!")
except Exception as e:
    print(f"Failed to connect to MongoDB: {e}")
    db = None

# In-memory storage (replace with database in production)
users_data = {}

# Load task pool and other functions (copy from existing app.py)
# ... (copy all the existing functions here)

# Initialize
load_user_data()
if db is not None:
    initialize_mongodb_collections()

@app.route('/')
def home():
    return render_template('index.html')

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        email = request.form.get("email")
        mobile = request.form.get("mobile")
        
        if not username or not password or not email or not mobile:
            flash("All fields are required", "error")
            return render_template("signup.html")
        
        # Check if username already exists
        if username in users_data:
            flash("Username already exists. Please choose another username.", "error")
            return render_template("signup.html")
        
        # Create new user
        users_data[username] = {
            'password': password,
            'email': email,
            'mobile': mobile,
            'score': 0,
            'current_level': 1,
            'completed_daily_tasks': [],
            'created_date': datetime.now().isoformat()
        }
        save_user_data()
        
        # Log the user in after successful signup
        session['username'] = username
        flash(f"Welcome {username}! Your account has been created successfully.", "success")
        return redirect(url_for("daily_task"))
    
    return render_template("signup.html")

@app.route("/signin", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        if not username or not password:
            flash("Username and password are required", "error")
            return render_template("signin.html")
        
        # Check if user exists and validate password
        if username in users_data:
            if users_data[username]['password'] == password:
                session['username'] = username
                flash(f"Welcome back {username}!", "success")
                return redirect(url_for("daily_task"))
            else:
                flash("Invalid password", "error")
        else:
            flash("Username not found. Please sign up first.", "error")
        
        return render_template("signin.html")
    
    return render_template("signin.html")

# Add the rest of your routes here...

if __name__ == '__main__':
    print("\n==================================================")
    print("🚀 Skill Share Learning Platform")
    print("==================================================")
    print("✅ Flask app initialized")
    print(f"✅ Gemini AI: {'Configured' if model else 'Disabled'}")
    print(f"✅ MongoDB: {'Connected' if db is not None else 'Disconnected'}")
    print("✅ User data loaded")
    print("==================================================")
    print("📚 Features available:")
    print("  - Dynamic weekly task system")
    print("  - AI-powered learning notes")
    print("  - Interactive quiz system")
    print("  - Progress tracking & analytics")
    print("  - Score storage in MongoDB")
    print("  - User statistics & leaderboard")
    print("==================================================")
    print("🌐 Access your app at: http://127.0.0.1:5000")
    print("==================================================")
    app.run(debug=True)
