from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_mysqldb import MySQL
from functools import wraps
import MySQLdb.cursors
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

# MySQL configuration
app.config["MYSQL_HOST"] = os.environ.get("MYSQL_HOST", "localhost")
app.config["MYSQL_USER"] = os.environ.get("MYSQL_USER", "root")
app.config["MYSQL_PASSWORD"] = os.environ.get("MYSQL_PASSWORD", "Chandu@123")
app.config["MYSQL_DB"] = os.environ.get("MYSQL_DB", "taskflow_db")
app.config["MYSQL_CURSORCLASS"] = "DictCursor"

mysql = MySQL(app)

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter your email and password.", "error")
            return render_template("login.html")

        cur = mysql.connection.cursor()
        cur.execute("SELECT id, name, email, password FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.", "error")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must contain at least 6 characters.", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        cur = mysql.connection.cursor()
        cur.execute("SELECT id FROM users WHERE email=%s", (email,))
        exists = cur.fetchone()

        if exists:
            cur.close()
            flash("An account with this email already exists.", "error")
            return render_template("register.html")

        hashed = generate_password_hash(password)
        cur.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, hashed)
        )
        mysql.connection.commit()
        cur.close()

        flash("Account created successfully. Please sign in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/dashboard")
@login_required
def dashboard():
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT id, title, description, due_date, priority, status, created_at
        FROM tasks
        WHERE user_id=%s
        ORDER BY
          CASE WHEN status='Pending' THEN 0 ELSE 1 END,
          due_date IS NULL,
          due_date ASC,
          created_at DESC
    """, (session["user_id"],))
    tasks = cur.fetchall()
    cur.close()
    return render_template("dashboard.html", tasks=tasks, user_name=session.get("user_name", "User"))

@app.route("/api/tasks", methods=["POST"])
@login_required
def create_task():
    data = request.get_json(silent=True) or request.form
    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    due_date = data.get("due_date") or None
    priority = data.get("priority", "Medium")
    status = data.get("status", "Pending")

    if not title:
        return jsonify({"success": False, "message": "Task title is required."}), 400

    if priority not in ("Low", "Medium", "High"):
        priority = "Medium"
    if status not in ("Pending", "Completed"):
        status = "Pending"

    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO tasks (user_id, title, description, due_date, priority, status)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (session["user_id"], title, description, due_date, priority, status))
    mysql.connection.commit()
    task_id = cur.lastrowid
    cur.close()

    return jsonify({"success": True, "message": "Task created.", "id": task_id})

@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
@login_required
def update_task(task_id):
    data = request.get_json(silent=True) or request.form
    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    due_date = data.get("due_date") or None
    priority = data.get("priority", "Medium")
    status = data.get("status", "Pending")

    if not title:
        return jsonify({"success": False, "message": "Task title is required."}), 400
    if priority not in ("Low", "Medium", "High"):
        priority = "Medium"
    if status not in ("Pending", "Completed"):
        status = "Pending"

    cur = mysql.connection.cursor()
    cur.execute("""
        UPDATE tasks
        SET title=%s, description=%s, due_date=%s, priority=%s, status=%s
        WHERE id=%s AND user_id=%s
    """, (title, description, due_date, priority, status, task_id, session["user_id"]))
    mysql.connection.commit()
    changed = cur.rowcount
    cur.close()

    if not changed:
        return jsonify({"success": False, "message": "Task not found."}), 404
    return jsonify({"success": True, "message": "Task updated."})

@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
@login_required
def delete_task(task_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM tasks WHERE id=%s AND user_id=%s", (task_id, session["user_id"]))
    mysql.connection.commit()
    changed = cur.rowcount
    cur.close()

    if not changed:
        return jsonify({"success": False, "message": "Task not found."}), 404
    return jsonify({"success": True, "message": "Task deleted."})

@app.route("/api/tasks/<int:task_id>/toggle", methods=["PATCH"])
@login_required
def toggle_task(task_id):
    cur = mysql.connection.cursor()
    cur.execute("""
        UPDATE tasks
        SET status = CASE WHEN status='Completed' THEN 'Pending' ELSE 'Completed' END
        WHERE id=%s AND user_id=%s
    """, (task_id, session["user_id"]))
    mysql.connection.commit()
    changed = cur.rowcount
    cur.close()

    if not changed:
        return jsonify({"success": False, "message": "Task not found."}), 404
    return jsonify({"success": True})

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
