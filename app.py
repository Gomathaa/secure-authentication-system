from flask import Flask, render_template, request, session, redirect
import sqlite3, random, string
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "secret123"

MAX_ATTEMPTS = 3

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        attempts INTEGER DEFAULT 0,
        total_attempts INTEGER DEFAULT 0,
        created_at TEXT,
        last_login TEXT,
        lock_time TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS logs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        time TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- CAPTCHA ----------------
def generate_captcha():
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(6))

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""

    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        try:
            cur.execute("""
            INSERT INTO users(username,password,created_at)
            VALUES (?,?,?)
            """, (user, pwd, str(datetime.now())))
            conn.commit()
            conn.close()
            return redirect("/")
        except:
            message = "User already exists!"

    return render_template("register.html", message=message)

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    message = ""

    if request.method == "GET":
        session["captcha"] = generate_captcha()

    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]
        captcha_input = request.form["captcha_input"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute("SELECT password, attempts, lock_time FROM users WHERE username=?", (user,))
        data = cur.fetchone()

        if not data:
            message = "User not found!"

        else:
            stored_pwd, attempts, lock_time = data

            # 🔒 CHECK LOCK
            if lock_time:
                lock_time_dt = datetime.strptime(lock_time, "%Y-%m-%d %H:%M:%S.%f")

                if datetime.now() < lock_time_dt:
                    remaining = (lock_time_dt - datetime.now()).seconds
                    message = f"🔒 Account locked! Try again in {remaining} seconds"
                    conn.close()
                    return render_template("login.html", message=message, captcha=session["captcha"])
                else:
                    # AUTO UNLOCK
                    attempts = 0
                    cur.execute("UPDATE users SET attempts=0, lock_time=NULL WHERE username=?", (user,))
                    conn.commit()

            # ❌ CAPTCHA WRONG
            if captcha_input != session.get("captcha"):
                attempts += 1

                cur.execute("""
                UPDATE users 
                SET attempts=?, total_attempts = total_attempts + 1 
                WHERE username=?
                """, (attempts, user))

                cur.execute("INSERT INTO logs(username,time) VALUES (?,?)",
                            (user, str(datetime.now())))

                conn.commit()

                message = f"❌ Wrong CAPTCHA! Attempts left: {MAX_ATTEMPTS - attempts}"

            # ✅ PASSWORD CORRECT
            elif pwd == stored_pwd:
                cur.execute("""
                UPDATE users 
                SET attempts=0, last_login=?, lock_time=NULL 
                WHERE username=?
                """, (str(datetime.now()), user))

                conn.commit()
                session["user"] = user
                conn.close()
                return redirect("/dashboard")

            # ❌ PASSWORD WRONG
            else:
                attempts += 1

                if attempts >= MAX_ATTEMPTS:
                    lock_until = datetime.now() + timedelta(minutes=1)

                    cur.execute("""
                    UPDATE users 
                    SET attempts=?, total_attempts = total_attempts + 1, lock_time=? 
                    WHERE username=?
                    """, (attempts, str(lock_until), user))

                    message = "🚫 Too many attempts! Account locked for 1 minute"

                else:
                    cur.execute("""
                    UPDATE users 
                    SET attempts=?, total_attempts = total_attempts + 1 
                    WHERE username=?
                    """, (attempts, user))

                    message = f"⚠ Wrong Password! Attempts left: {MAX_ATTEMPTS - attempts}"

                cur.execute("INSERT INTO logs(username,time) VALUES (?,?)",
                            (user, str(datetime.now())))

                conn.commit()

        session["captcha"] = generate_captcha()
        conn.close()

    return render_template("login.html", message=message, captcha=session.get("captcha"))

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    user = session["user"]

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    SELECT id, created_at, last_login, attempts, total_attempts 
    FROM users WHERE username=?
    """, (user,))
    data = cur.fetchone()

    cur.execute("SELECT time FROM logs WHERE username=?", (user,))
    logs = cur.fetchall()

    conn.close()

    # STATUS
    if data[3] >= MAX_ATTEMPTS:
        status = "🔴 Locked"
    elif data[3] > 0:
        status = "🟠 Under Attack"
    else:
        status = "🟢 Secure"

    return render_template("dashboard.html",
                           user=user,
                           user_id=data[0],
                           created=data[1],
                           last_login=data[2],
                           attempts=data[3],
                           total_attempts=data[4],
                           status=status,
                           logs=logs)

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)