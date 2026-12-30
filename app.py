import os, sqlite3, math
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "ganti-secret-key-untuk-deployment")
DB = os.path.join(os.path.dirname(__file__), "mbti.db")

DEFAULT_QUESTIONS = [
("Saya mendapatkan energi ketika berinteraksi dengan banyak orang.", "E"),
("Saya lebih nyaman menghabiskan waktu untuk berpikir sendiri.", "I"),
("Saya memperhatikan fakta dan detail nyata.", "S"),
("Saya tertarik pada pola, kemungkinan, dan gambaran besar.", "N"),
("Saya biasanya mengambil keputusan berdasarkan logika.", "T"),
("Saya mempertimbangkan perasaan orang lain saat mengambil keputusan.", "F"),
("Saya menyukai rencana dan jadwal yang teratur.", "J"),
("Saya lebih suka bersikap fleksibel dan spontan.", "P"),
("Saya mudah memulai percakapan dalam kelompok.", "E"),
("Saya perlu waktu sendiri untuk mengisi kembali energi.", "I"),
("Saya belajar paling baik melalui contoh yang konkret.", "S"),
("Saya sering membayangkan berbagai kemungkinan masa depan.", "N"),
("Saya berusaha objektif ketika menghadapi masalah.", "T"),
("Saya peka terhadap suasana hati orang di sekitar.", "F"),
("Saya merasa tenang jika tugas diselesaikan lebih awal.", "J"),
("Saya senang menyesuaikan rencana ketika ada hal baru.", "P"),
("Saya suka berdiskusi untuk mengembangkan ide.", "E"),
("Saya cenderung mengamati sebelum berbicara.", "I"),
("Saya mempercayai pengalaman langsung dan informasi praktis.", "S"),
("Saya sering menghubungkan ide-ide yang tampaknya tidak berkaitan.", "N"),
("Saya menilai sesuatu dengan konsisten dan masuk akal.", "T"),
("Saya mengutamakan keharmonisan dalam hubungan.", "F"),
("Saya suka membuat daftar hal yang harus dikerjakan.", "J"),
("Saya menikmati pilihan yang terbuka dan tidak terlalu kaku.", "P"),
]

# Prototipe awal untuk demonstrasi pembelajaran. Ganti dengan dataset penelitian
# yang tervalidasi sebelum menarik kesimpulan atau mengklaim akurasi ilmiah.
def build_training_data(questions):
    # Membuat prototipe 16 tipe berdasarkan dimensi pada daftar pertanyaan aktif.
    data = []
    for mask in range(16):
        axes = [
            "E" if not (mask & 1) else "I",
            "S" if not (mask & 2) else "N",
            "T" if not (mask & 4) else "F",
            "J" if not (mask & 8) else "P",
        ]
        label = "".join(axes)
        vector = []
        for q in questions:
            dimension = q["dimension"]
            axis_index = 0 if dimension in ("E", "I") else 1 if dimension in ("S", "N") else 2 if dimension in ("T", "F") else 3
            vector.append(1 if dimension == axes[axis_index] else 0)
        data.append((vector, label))
    return data

def knn_predict(answer_vector, questions, k=3):
    training_data = build_training_data(questions)
    distances = []
    for vector, label in training_data:
        distance = math.sqrt(sum((a-b)**2 for a, b in zip(answer_vector, vector)))
        distances.append((distance, label))
    nearest = sorted(distances, key=lambda x: x[0])[:k]
    votes = {}
    for distance, label in nearest:
        votes[label] = votes.get(label, 0) + 1
    result = sorted(votes.items(), key=lambda x: (-x[1], x[0]))[0][0]
    return result, nearest

def connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = connect()
    conn.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
        username TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'user')""")
    conn.execute("""CREATE TABLE IF NOT EXISTS questions(
        id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT NOT NULL, dimension TEXT NOT NULL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS results(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        mbti TEXT NOT NULL, created_at TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id))""")
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.execute("INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)",
                     ("Administrator", "admin", generate_password_hash("admin123"), "admin"))
    if conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0] == 0:
        conn.executemany("INSERT INTO questions(text,dimension) VALUES(?,?)", DEFAULT_QUESTIONS)
    conn.commit()
    conn.close()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Halaman ini hanya untuk admin.", "danger")
            return redirect(url_for("dashboard"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name, username = request.form["name"].strip(), request.form["username"].strip()
        password = request.form["password"]
        if len(password) < 8:
            flash("Password minimal 8 karakter.", "danger")
            return render_template("register.html")
        conn = connect()
        try:
            conn.execute("INSERT INTO users(name,username,password) VALUES(?,?,?)",
                         (name, username, generate_password_hash(password)))
            conn.commit()
            flash("Registrasi berhasil. Silakan login.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username sudah digunakan.", "danger")
        finally:
            conn.close()
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        conn = connect()
        user = conn.execute("SELECT * FROM users WHERE username=?", (request.form["username"].strip(),)).fetchone()
        conn.close()
        if user and check_password_hash(user["password"], request.form["password"]):
            session.clear()
            session.update(user_id=user["id"], name=user["name"], role=user["role"])
            return redirect(url_for("admin_dashboard" if user["role"] == "admin" else "dashboard"))
        flash("Username atau password tidak sesuai.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah logout.", "info")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    conn = connect()
    last = conn.execute("SELECT * FROM results WHERE user_id=? ORDER BY id DESC LIMIT 1", (session["user_id"],)).fetchone()
    count = conn.execute("SELECT COUNT(*) FROM results WHERE user_id=?", (session["user_id"],)).fetchone()[0]
    conn.close()
    return render_template("dashboard.html", last=last, count=count)

@app.route("/tes", methods=["GET","POST"])
@login_required
def test():
    conn = connect()
    questions = conn.execute("SELECT * FROM questions ORDER BY id").fetchall()
    if request.method == "POST":
        answers = []
        for q in questions:
            value = request.form.get(f"q{q['id']}")
            if value not in ("0","1"):
                flash("Mohon jawab seluruh pertanyaan.", "warning")
                conn.close()
                return render_template("test.html", questions=questions)
            answers.append(int(value))
        # Jawaban 1 berarti setuju; jawaban 0 berarti tidak setuju.
        # Untuk setiap item, nilai 1 merepresentasikan preferensi dimensi pada kolom.
        # Klasifikasi demo menggunakan jarak Euclidean ke prototipe MBTI.
        mbti, nearest = knn_predict(answers, questions, k=3)
        conn.execute("INSERT INTO results(user_id,mbti,created_at) VALUES(?,?,?)",
                     (session["user_id"], mbti, datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
        result_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.close()
        return redirect(url_for("result", result_id=result_id))
    conn.close()
    return render_template("test.html", questions=questions)

@app.route("/hasil/<int:result_id>")
@login_required
def result(result_id):
    conn = connect()
    item = conn.execute("SELECT * FROM results WHERE id=? AND user_id=?",
                        (result_id, session["user_id"])).fetchone()
    conn.close()
    if not item:
        flash("Hasil tidak ditemukan.", "danger")
        return redirect(url_for("dashboard"))
    return render_template("result.html", item=item, description=MBTI_INFO.get(item["mbti"], "Informasi belum tersedia."))

@app.route("/riwayat")
@login_required
def history():
    conn = connect()
    rows = conn.execute("SELECT * FROM results WHERE user_id=? ORDER BY id DESC", (session["user_id"],)).fetchall()
    conn.close()
    return render_template("history.html", rows=rows)

@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    conn = connect()
    users = conn.execute("SELECT COUNT(*) FROM users WHERE role='user'").fetchone()[0]
    results = conn.execute("SELECT COUNT(*) FROM results").fetchone()[0]
    questions = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    conn.close()
    return render_template("admin.html", users=users, results=results, questions=questions)

@app.route("/admin/pertanyaan", methods=["GET","POST"])
@login_required
@admin_required
def manage_questions():
    conn = connect()
    if request.method == "POST":
        text, dimension = request.form["text"].strip(), request.form["dimension"]
        if dimension not in ("E","I","S","N","T","F","J","P") or not text:
            flash("Data pertanyaan tidak valid.", "danger")
        else:
            conn.execute("INSERT INTO questions(text,dimension) VALUES(?,?)", (text, dimension))
            conn.commit()
            flash("Pertanyaan berhasil ditambahkan.", "success")
    rows = conn.execute("SELECT * FROM questions ORDER BY id").fetchall()
    conn.close()
    return render_template("questions.html", questions=rows)

@app.route("/admin/pertanyaan/hapus/<int:qid>", methods=["POST"])
@login_required
@admin_required
def delete_question(qid):
    conn = connect()
    conn.execute("DELETE FROM questions WHERE id=?", (qid,))
    conn.commit()
    conn.close()
    flash("Pertanyaan dihapus.", "info")
    return redirect(url_for("manage_questions"))

MBTI_INFO = {
"ISTJ":"Terstruktur, teliti, bertanggung jawab, dan menyukai kejelasan.",
"ISFJ":"Peduli, tekun, suportif, dan memperhatikan kebutuhan sekitar.",
"INFJ":"Reflektif, idealis, berorientasi pada makna, dan empatik.",
"INTJ":"Strategis, mandiri, analitis, dan berorientasi pada tujuan.",
"ISTP":"Praktis, tenang, analitis, dan suka memahami cara kerja sesuatu.",
"ISFP":"Peka, fleksibel, rendah hati, dan menghargai pengalaman pribadi.",
"INFP":"Idealis, imajinatif, reflektif, dan berpegang pada nilai pribadi.",
"INTP":"Logis, ingin tahu, konseptual, dan senang mengeksplorasi ide.",
"ESTP":"Adaptif, realistis, spontan, dan berorientasi pada tindakan.",
"ESFP":"Ramah, ekspresif, spontan, dan menikmati kebersamaan.",
"ENFP":"Antusias, kreatif, terbuka pada kemungkinan, dan komunikatif.",
"ENTP":"Inovatif, argumentatif secara konstruktif, dan senang tantangan ide.",
"ESTJ":"Terorganisasi, tegas, praktis, dan fokus pada pelaksanaan.",
"ESFJ":"Hangat, kooperatif, perhatian, dan menghargai hubungan sosial.",
"ENFJ":"Komunikatif, suportif, persuasif, dan berorientasi pada perkembangan orang.",
"ENTJ":"Tegas, strategis, percaya diri, dan berorientasi pada pencapaian."
}

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
