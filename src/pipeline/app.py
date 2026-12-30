import os

from db_script import User, db
from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, session, url_for, flash
from werkzeug.utils import secure_filename

load_dotenv()


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

ALLOWED_EXTENSIONS = {"csv", "xlsx", "txt", "db", "json", "yaml"}
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

db.init_app(app)


@app.route("/")
def index():
    return render_template("index.html", username=session.get("username"))


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            error = "All fields are required."
        elif "@" not in email or "." not in email:
            error = "Please enter a valid email address."
        elif User.query.filter_by(username=username).first():
            error = "Username is already taken."
        elif User.query.filter_by(email=email).first():
            error = "Email is already registered."
        else:
            new_user = User(username=username, email=email)
            new_user.set_password(password)
            db.session.add(new_user)
            db.session.commit()
            return redirect(url_for("login"))

    return render_template("register.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session["username"] = user.username
            return redirect(url_for("index"))
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("index"))

@app.route("/upload", methods=["GET", "POST"])
def upload_file():
    error = None
    if "username" not in session:
        flash("Please login to upload files.")
        return redirect(url_for('login'))

    if request.method == "POST":
        file = request.files.get("upload_file")

        if not file or file.filename == "":
            flash("No file selected")
            return redirect(request.url)

        if allowed_file(file.filename):
            filename = secure_filename(file.filename)
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            flash("File uploaded successfully!")
            return redirect(url_for("upload_file"))
        else:
            flash("File type not allowed.")

    return render_template("uploads.html", error=error)


if __name__ == "__main__":
    app.run(debug=True)
