import os
import sqlite3

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, current_user, logout_user
from werkzeug.utils import secure_filename
# Initialize Flask application
app = Flask(__name__)

# Secret key for sessions and flash messages
app.config["SECRET_KEY"] = "lab11-profile-secret-key"

# Upload folder configuration
app.config["UPLOAD_FOLDER"] = os.path.join("static", "uploads")

# Allowed image extensions
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

# Allowed MIME types
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png"}



# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)

# Redirect users to the login page if they are not logged in
login_manager.login_view = "login"

# Create database and user profile table
def init_db():
    conn = sqlite3.connect("profile.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            display_name TEXT NOT NULL,
            profile_picture TEXT DEFAULT 'default.png'
        )
    """)

    conn.commit()
    conn.close()


init_db()

# User model for Flask-Login
class User(UserMixin):
    def __init__(self, user_id, username, display_name, profile_picture):
        self.id = user_id
        self.username = username
        self.display_name = display_name
        self.profile_picture = profile_picture


# Load user from database
@login_manager.user_loader
def load_user(user_id):
    conn = sqlite3.connect("profile.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,)
    )

    user = cursor.fetchone()
    conn.close()

    if user:
        return User(user[0], user[1], user[2], user[3])

    return None

# Check if uploaded file is an allowed image
def allowed_file(file):
    if file.filename == "":
        return False

    extension = file.filename.rsplit(".", 1)[-1].lower()

    return (
        "." in file.filename
        and extension in ALLOWED_EXTENSIONS
        and file.mimetype in ALLOWED_MIME_TYPES
    )

# Login route
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()

        if not username:
            flash("Please enter a username.")
            return redirect(url_for("login"))

        conn = sqlite3.connect("profile.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT OR IGNORE INTO users (username, display_name) VALUES (?, ?)",
            (username, username)
        )

        conn.commit()

        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )

        user_data = cursor.fetchone()
        conn.close()

        user = User(
            user_data[0],
            user_data[1],
            user_data[2],
            user_data[3]
        )

        login_user(user)

        return redirect(url_for("dashboard"))

    return render_template("login.html")

# Dashboard and profile update route
@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    if request.method == "POST":
        display_name = request.form.get("display_name", "").strip()
        profile_picture = request.files.get("profile_picture")

        if not display_name:
            flash("Display name cannot be empty.")
            return redirect(url_for("dashboard"))

        filename = current_user.profile_picture

        if profile_picture and profile_picture.filename:
            if not allowed_file(profile_picture):
                flash("Only JPG, JPEG, and PNG images are allowed.")
                return redirect(url_for("dashboard"))

            filename = secure_filename(profile_picture.filename)

            filename = f"{current_user.id}_{filename}"

            os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

            upload_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )

            profile_picture.save(upload_path)

        conn = sqlite3.connect("profile.db")
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE users
            SET display_name = ?, profile_picture = ?
            WHERE id = ?
        """, (display_name, filename, current_user.id))

        conn.commit()
        conn.close()

        current_user.display_name = display_name
        current_user.profile_picture = filename

        flash("Profile updated successfully!")

        return redirect(url_for("dashboard"))

    return render_template("dashboard.html", user=current_user)

# Logout route
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for("login"))

# Home route
@app.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# Run Flask application
if __name__ == "__main__":
    app.run(debug=True)