#  Smart Student Complaint & Management System

## Technologies Used
- **Backend:** Python + Flask
- **Database:** MongoDB
- **Frontend:** HTML + CSS + JavaScript
- **Charts:** Chart.js

---

## Features
-  Student Register & Login
-  Department-wise Complaints (Canteen, Hostel, Classroom, Library, Academics)
-  Auto Priority Detection (AI keyword detection)
-  Photo Upload with Complaint
-  Unique Complaint ID (CPL-2024-XXXX)
-  Track Complaint without Login
-  Complaint Status: Pending → In Progress → Resolved
-  Feedback & Star Rating after Resolution
-  Admin Panel with Analytics Chart
-  Department-wise Admin Login
-  Notice Board from Admin
-  Modern Responsive UI

---

##  Folder Structure
```
smart_student_portal/
├── app.py
├── static/
│   ├── css/
│   │   └── style.css        ← Edit this to change theme/colors
│   └── uploads/             ← Photos saved here (auto created)
└── templates/
    ├── index.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── complaint.html
    ├── my_complaints.html
    ├── track.html
    ├── feedback.html
    ├── admin_login.html
    ├── admin.html
    └── students.html
```

---

##  How to Run

### Step 1 — Install Python libraries
```bash
pip install flask pymongo werkzeug
```

### Step 2 — Start MongoDB
Open **MongoDB Compass** → Click **Connect**

### Step 3 — Run the app
```bash
python app.py
```

### Step 4 — Open in browser
```
http://localhost:5000
```

### Step 5 — Setup Admin (ONE TIME ONLY)
Visit: `http://localhost:5000/setup`

---

##  Login Credentials (after /setup)

| Role | Username | Password |
|------|----------|----------|
| Main Admin | admin | admin123 |
| Canteen Admin | canteen | dept123 |
| Hostel Admin | hostel | dept123 |
| Classroom Admin | classroom | dept123 |
| Library Admin | library | dept123 |
| Academics Admin | academics | dept123 |

---

##  How to Change Theme / Colors
Open `static/css/style.css` and change the variables at the top:

```css
:root {
  --primary:    #4f46e5;   /* Main color - change this! */
  --accent:     #06b6d4;   /* Accent color */
  --success:    #10b981;   /* Green */
  --warning:    #f59e0b;   /* Yellow */
  --danger:     #ef4444;   /* Red */
  --bg:         #f1f5f9;   /* Page background */
}
```

---

##  Future Scope (for report)
- MERN Stack (React + Node.js) conversion
- Email notifications on resolve
- Mobile app using React Native
- AI chatbot for complaint guidance
- SMS alerts using Twilio
