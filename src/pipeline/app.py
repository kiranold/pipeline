import os
from os import error
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
from db_script import db, User
from sqlalchemy.sql.functions import user
from werkzeug.http import email

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
	db.create_all()

@app.route("/")
def index():
	return render_template("index.html", username=session.get("username"))

@app.route("/register", methods=["GET","POST"])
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

if __name__ == "__main__":
	app.run(debug=True)
