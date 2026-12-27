from os import error

from flask import Flask, render_template, request, redirect, session, url_for

app = Flask(__name__)
app.secret_key = "randomness21#$247382879274093720978***%#$"

@app.route("/")
def index():
	return render_template("index.html", username=session.get("username"))

@app.route("/login", methods=["GET", "POST"])
def login():
	error = None
	if request.method == "POST":
		username = request.form.get("username")
		password = request.form.get("password")

		if username == "admin" and password == "kiranold":
			session["username"] = username
			return redirect(url_for("index"))
		error = "Invalid username or password"

	return render_template("login.html", error=error)

@app.route("/logout")
def logout():
	session.pop("username", None)
	return redirect(url_for("index"))

if __name__ == "__main__":
	app.run(debug=True)
