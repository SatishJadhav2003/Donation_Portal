# 💝 Charity Platform - TYBSc College Project

A simple, beginner-friendly full-stack donation web application built with HTML, CSS, Vanilla JavaScript, Flask, and SQLite.

---

## 📋 Project Structure

```
Donation_Portal/
├── UI/
│   ├── index.html          (Home page - view donation cards)
│   ├── login.html          (Beneficiary login)
│   ├── register.html       (Beneficiary registration)
│   ├── add_post.html       (Create donation request)
│   ├── donate.html         (Make a donation)
│   ├── css/
│   │   └── style.css       (Styling)
│   └── js/
│       └── script.js       (Shared JavaScript utilities)
│
└── API/
    ├── app.py              (Flask application)
    ├── db.py               (Database helper functions)
    ├── models.sql          (Database schema)
    ├── requirements.txt    (Python dependencies)
    └── uploads/            (File storage)
        ├── profile_photos/
        └── qr_codes/
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- A modern web browser
- Terminal/Command Prompt

### Installation Steps

#### Step 1: Install Python Dependencies

```bash
cd Donation_Portal/API
pip install -r requirements.txt
```

#### Step 2: Start the Backend Server

```bash
cd Donation_Portal/API
python app.py
```

You should see:
```
✓ Database initialized
 * Running on http://127.0.0.1:5000
```

**Keep this terminal open** while using the application.

#### Step 3: Open the Frontend

Open a new terminal/command prompt and:

**Option A: Using Python's Built-in Server**
```bash
cd Donation_Portal/UI
python -m http.server 8000
```

Then open your browser and go to: `http://localhost:8000`

**Option B: Using a Live Server Extension**
- Install the "Live Server" extension in VS Code
- Right-click on `index.html` and select "Open with Live Server"

**Option C: Direct File Access**
- Simply open `Donation_Portal/UI/index.html` in your browser

---

## 📖 How to Use the Application

### 1️⃣ **Home Page** (`index.html`)
- View all donation requests
- Search for specific donations
- Click "Donate Now" to contribute
- Login/Register to create your own requests

### 2️⃣ **Register** (`register.html`)
Become a beneficiary and create donation requests

**Fields:**
- Full name
- Email (must be unique)
- Mobile number (10 digits)
- Address
- Gender
- Problem title (what you need help with)
- Problem description (detailed explanation)
- Password
- Profile photo (optional)
- UPI QR code (optional)

### 3️⃣ **Login** (`login.html`)
Log in with your registered email and password

### 4️⃣ **Create Donation Request** (`add_post.html`)
After login, create a donation request

**Fields:**
- Problem title
- Detailed description
- Photo (optional)
- UPI QR code (optional)

### 5️⃣ **Make a Donation** (`donate.html`)
Donate to a specific request

**Fields:**
- Your name
- Mobile number
- Donation amount

---

## 💾 Database Schema

### users (Beneficiaries)
```sql
id, name, mobile_number, email, address, gender, 
problem, description, hashed_password, 
profile_pic_path, upi_qr_path, created_at
```

### posts (Donation Requests)
```sql
id, user_id, title, description, photo_path, 
upi_qr_path, created_at
```

### donations (Donation Records)
```sql
id, post_id, donor_name, mobile_number, 
amount, donation_date
```

---

## 🔌 API Endpoints

### Authentication
- `POST /register` - Register new beneficiary
- `POST /login` - Login
- `POST /logout` - Logout
- `GET /check-auth` - Check if user is logged in

### Posts
- `GET /posts` - Get all donation requests
- `GET /posts/<id>` - Get single post details
- `POST /create_post` - Create new donation request
- `GET /my_posts` - Get current user's posts

### Donations
- `POST /donate` - Record a donation
- `GET /post/<id>/donations` - Get donations for a post

### Utilities
- `GET /user/<id>` - Get user profile
- `GET /health` - Check API status

---

## 🛠️ Technical Stack

| Layer | Technology |
|-------|-----------|
| Frontend | HTML, CSS, Vanilla JavaScript |
| Backend | Python Flask |
| Database | SQLite |
| Authentication | Session-based (username/password) |
| File Upload | Multipart form data |

---

## 📝 Important Notes

### Security for College Project
- ✅ Passwords are hashed using Werkzeug
- ✅ Sessions are used for authentication
- ⚠️ Change `app.secret_key` before deployment
- ⚠️ This is a college project - not for production use

### File Uploads
- Uploaded files are stored in `API/uploads/`
- Profile photos → `API/uploads/profile_photos/`
- QR codes → `API/uploads/qr_codes/`
- Maximum file size: 16 MB
- Allowed formats: PNG, JPG, JPEG, GIF

### CORS (Cross-Origin Resource Sharing)
- Enabled for local development
- Backend runs on: `http://127.0.0.1:5000`
- Frontend runs on: `http://localhost:8000` or direct file access

---

## ❓ Troubleshooting

### Issue: "Connection error" when trying to register/login
**Solution:** Make sure the Flask backend is running:
```bash
cd Donation_Portal/API
python app.py
```

### Issue: Database file not found
**Solution:** The database is created automatically on first run. If issues persist:
```bash
cd Donation_Portal/API
rm donation_portal.db  # Delete old database
python app.py          # Recreate
```

### Issue: "Address already in use" error
**Solution:** The port 5000 is already in use. Change the port in `app.py`:
```python
app.run(debug=True, host='127.0.0.1', port=5001)  # Change 5000 to 5001
```

### Issue: File upload not working
**Solution:** Ensure the uploads folders exist. They are created automatically, but you can manually create:
```bash
mkdir -p API/uploads/profile_photos
mkdir -p API/uploads/qr_codes
```

---

## 🎯 Features Implemented

✅ User Registration with file upload
✅ Secure login with password hashing
✅ Create donation requests
✅ View all donation requests
✅ Search functionality
✅ Make donations
✅ View donation history
✅ Responsive design (mobile-friendly)
✅ Simple and clean UI
✅ No external frontend framework

---

## 📚 Project Learning Outcomes

This project demonstrates:
- HTML form creation and validation
- CSS styling and responsive design
- Vanilla JavaScript fetch API
- Python Flask web framework
- SQLite database operations
- File upload handling
- Session-based authentication
- API development
- Form handling (GET/POST requests)

---

## 👨‍💻 Developer Notes

### Code Comments
All code includes comments explaining functionality for easy understanding.

### Beginner-Friendly
- No complex design patterns
- No heavy frameworks
- Simple, readable code
- Well-documented APIs

### Customization
- Change colors in `UI/css/style.css`
- Modify form fields in HTML files
- Add new endpoints in `API/app.py`
- Adjust database schema in `API/models.sql`

---

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review code comments in the source files
3. Check browser console for error messages (F12)
4. Verify Flask API is running and accessible

---

## 📄 License

This is a college project for TYBSc Computer Science final year.

---

**Made with ❤️ for learning and helping those in need.**
