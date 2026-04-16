from flask import Flask, render_template, request, redirect, session, url_for
from pymongo import MongoClient
from bson.objectid import ObjectId
import hashlib, os, random, string
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "smart_portal_secret_2024"

client = MongoClient("mongodb://localhost:27017/")
db = client["student_db"]
students   = db["students"]
complaints = db["complaints"]
admins     = db["admins"]
notices    = db["notices"]

UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "pdf"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

def generate_complaint_id():
    year = datetime.now().year
    rand = "".join(random.choices(string.digits, k=4))
    return f"CPL-{year}-{rand}"

def auto_priority(text):
    high_words   = ["urgent","broken","not working","damaged","emergency","dirty","smell","fight","injury","flood","fire"]
    medium_words = ["problem","issue","bad","poor","slow","late","missing","wrong","noise"]
    text_lower   = text.lower()
    if any(w in text_lower for w in high_words):   return "High"
    if any(w in text_lower for w in medium_words): return "Medium"
    return "Low"

CATEGORIES = ["Canteen", "Hostel", "Classroom", "Library", "Academics"]
DEPT_ADMINS = {"canteen":"Canteen","hostel":"Hostel","classroom":"Classroom","library":"Library","academics":"Academics"}

@app.route("/")
def home():
    all_notices = list(notices.find().sort("date", -1).limit(5))
    return render_template("index.html", notices=all_notices)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name     = request.form["name"]
        irn      = request.form["irn"].strip().upper()
        branch   = request.form["branch"]
        password = request.form["password"]
        if students.find_one({"irn": irn}):
            return render_template("register.html", error="IRN already registered!")
        students.insert_one({"name":name,"irn":irn,"branch":branch,"password":hash_password(password)})
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        irn      = request.form["irn"].strip().upper()
        password = request.form["password"]
        student  = students.find_one({"irn":irn,"password":hash_password(password)})
        if student:
            session["student_id"]   = str(student["_id"])
            session["student_name"] = student["name"]
            session["irn"]          = student["irn"]
            return redirect(url_for("dashboard"))
        return render_template("login.html", error="Invalid IRN or Password!")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/dashboard")
def dashboard():
    if "student_id" not in session:
        return redirect(url_for("login"))
    my_list  = list(complaints.find({"student_id": session["student_id"]}))
    total    = len(my_list)
    pending  = sum(1 for c in my_list if c["status"] == "Pending")
    in_prog  = sum(1 for c in my_list if c["status"] == "In Progress")
    resolved = sum(1 for c in my_list if c["status"] == "Resolved")
    all_notices = list(notices.find().sort("date", -1).limit(3))
    return render_template("dashboard.html",
        name=session["student_name"], irn=session["irn"],
        total=total, pending=pending, in_prog=in_prog, resolved=resolved,
        notices=all_notices)

@app.route("/complaint", methods=["GET", "POST"])
@app.route("/complaint/<category>", methods=["GET", "POST"])
def complaint(category=None):
    if "student_id" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        category    = request.form["category"]
        title       = request.form["title"]
        description = request.form["description"]
        priority    = auto_priority(description)
        photo_name  = None
        if "photo" in request.files:
            photo = request.files["photo"]
            if photo and photo.filename and allowed_file(photo.filename):
                filename    = secure_filename(photo.filename)
                unique_name = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
                photo.save(os.path.join(app.config["UPLOAD_FOLDER"], unique_name))
                photo_name  = unique_name
        complaints.insert_one({
            "complaint_id":  generate_complaint_id(),
            "student_id":    session["student_id"],
            "student_name":  session["student_name"],
            "irn":           session["irn"],
            "category":      category,
            "title":         title,
            "description":   description,
            "priority":      priority,
            "photo":         photo_name,
            "status":        "Pending",
            "feedback":      None,
            "rating":        None,
            "date":          datetime.now().strftime("%d %b %Y, %I:%M %p")
        })
        return redirect(url_for("my_complaints"))
    return render_template("complaint.html", categories=CATEGORIES, selected=category)

@app.route("/my_complaints")
def my_complaints():
    if "student_id" not in session:
        return redirect(url_for("login"))
    my_list = list(complaints.find({"student_id": session["student_id"]}).sort("date", -1))
    return render_template("my_complaints.html", complaints=my_list)

@app.route("/track", methods=["GET", "POST"])
def track():
    complaint_data = None
    error = None
    if request.method == "POST":
        cid = request.form["complaint_id"].strip().upper()
        complaint_data = complaints.find_one({"complaint_id": cid})
        if not complaint_data:
            error = f"No complaint found with ID: {cid}"
    return render_template("track.html", complaint=complaint_data, error=error)

@app.route("/feedback/<complaint_id>", methods=["GET", "POST"])
def feedback(complaint_id):
    if "student_id" not in session:
        return redirect(url_for("login"))
    c = complaints.find_one({"_id": ObjectId(complaint_id)})
    if not c:
        return redirect(url_for("my_complaints"))
    if request.method == "POST":
        complaints.update_one({"_id": ObjectId(complaint_id)},
            {"$set": {"feedback": request.form["feedback"], "rating": int(request.form["rating"])}})
        return redirect(url_for("my_complaints"))
    return render_template("feedback.html", complaint=c)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        admin    = admins.find_one({"username":username,"password":hash_password(password)})
        if admin:
            session["admin"]      = True
            session["admin_name"] = username
            session["admin_dept"] = admin.get("department", "All")
            return redirect(url_for("admin_panel"))
        return render_template("admin_login.html", error="Invalid credentials!")
    return render_template("admin_login.html")

@app.route("/admin")
def admin_panel():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    dept            = session.get("admin_dept", "All")
    filter_status   = request.args.get("status", "All")
    filter_priority = request.args.get("priority", "All")
    query = {}
    if dept != "All":            query["category"] = dept
    if filter_status != "All":   query["status"]   = filter_status
    if filter_priority != "All": query["priority"]  = filter_priority
    all_complaints = list(complaints.find(query).sort("date", -1))
    base_q = {"category": dept} if dept != "All" else {}
    total    = complaints.count_documents(base_q)
    pending  = complaints.count_documents({**base_q, "status": "Pending"})
    in_prog  = complaints.count_documents({**base_q, "status": "In Progress"})
    resolved = complaints.count_documents({**base_q, "status": "Resolved"})
    cat_data = [{"category": cat, "count": complaints.count_documents({"category": cat})} for cat in CATEGORIES]
    all_notices = list(notices.find().sort("date", -1))
    return render_template("admin.html",
        complaints=all_complaints, total=total, pending=pending,
        in_prog=in_prog, resolved=resolved, dept=dept,
        filter_status=filter_status, filter_priority=filter_priority,
        cat_data=cat_data, notices=all_notices)

@app.route("/update_status/<id>/<status>")
def update_status(id, status):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    complaints.update_one({"_id": ObjectId(id)}, {"$set": {"status": status}})
    return redirect(url_for("admin_panel"))

@app.route("/admin/notice", methods=["POST"])
def add_notice():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    notices.insert_one({"title":request.form["title"],"message":request.form["message"],
        "by":session["admin_name"],"date":datetime.now().strftime("%d %b %Y, %I:%M %p")})
    return redirect(url_for("admin_panel"))

@app.route("/admin/notice/delete/<id>")
def delete_notice(id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    notices.delete_one({"_id": ObjectId(id)})
    return redirect(url_for("admin_panel"))

@app.route("/students")
def view_students():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    return render_template("students.html", students=list(students.find()))

@app.route("/setup")
def setup():
    if not admins.find_one({"username": "admin"}):
        admins.insert_one({"username":"admin","password":hash_password("admin123"),"department":"All"})
    for u, d in DEPT_ADMINS.items():
        if not admins.find_one({"username": u}):
            admins.insert_one({"username":u,"password":hash_password("dept123"),"department":d})
    return "<h2>Setup Complete!</h2><p>admin / admin123</p><a href='/'>Home</a>"

if __name__ == "__main__":
    app.run(debug=True)