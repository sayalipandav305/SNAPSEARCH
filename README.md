# 📸 SnapSearch AI

SnapSearch AI is an AI-powered face recognition web application that automatically finds a user's photos from shared event albums. Instead of manually searching through hundreds of images, users simply register with a selfie, and the application identifies and displays all matching photos using facial recognition.

---

## ✨ Features

- 🔐 User Authentication (Signup & Login)
- 👤 Face Registration using a Profile Image
- 🤖 AI-powered Face Recognition with DeepFace
- 📁 Create Event Albums
- 🤝 Join Albums using Album Code
- 📷 Upload Multiple Images
- 🔍 Automatic Face Matching
- 🖼️ View Only Your Matching Photos
- 📦 Download Album Images
- 💾 MongoDB Database Integration

---

## 🛠️ Tech Stack

### Frontend
- HTML
- CSS
- Jinja2 Templates

### Backend
- Flask
- Flask Session
- Flask PyMongo

### Database
- MongoDB

### AI & Face Recognition
- DeepFace
- FaceNet512
- RetinaFace
- TensorFlow

---

## 📂 Project Structure

```
SNAPSEARCH
│
├── image_store.py        # Main application (Current Version)
├── templates/
├── static/
├── images/
│   ├── users/
│   └── uploads/
├── requirements.txt
├── Procfile
├── render.yaml
└── README.md
```

---

## ⚙️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/sayalipandav305/SNAPSEARCH.git
cd SNAPSEARCH
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

Activate it

**Windows**

```bash
.venv\Scripts\activate
```

**macOS/Linux**

```bash
source .venv/bin/activate
```

---

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Create a `.env` File

```env
MONGO_URI=mongodb://localhost:27017/face_matching
SECRET_KEY=your_secret_key
PORT=5002
UPLOAD_ROOT=images
```

---

### 5. Start MongoDB

```bash
mongod
```

---

### 6. Run the Application

```bash
python image_store.py
```

Open:

```
http://127.0.0.1:5002
```

---

## 📖 How It Works

1. User signs up with a profile image.
2. DeepFace extracts the user's facial embedding.
3. The embedding is stored in MongoDB.
4. Users create or join event albums.
5. Uploaded album images are processed using DeepFace.
6. Face embeddings are compared using cosine similarity.
7. Matching images are displayed only to the corresponding user.

---

## 🧠 AI Pipeline

```
User Image
      │
      ▼
DeepFace (FaceNet512)
      │
      ▼
Generate Face Embedding
      │
      ▼
Store Embedding in MongoDB
      │
      ▼
Compare with Album Embeddings
      │
      ▼
Return Matching Images
```

---

## 📸 Screenshots

Add screenshots here:

- Login Page
- Signup Page
- Homepage
- Create Album
- Join Album
- Face Matching Results

---

## 🚀 Future Improvements

- Email Verification
- OTP Authentication
- Face Recognition Accuracy Improvements
- Cloud Image Storage
- Mobile Responsive UI
- Admin Dashboard
- Album Sharing via Link
- Multi-face Detection
- Performance Optimization

---

## 📌 Note

The current implementation uses **MongoDB**, **DeepFace**, and **image_store.py** as the primary application entry point.

Some older MySQL-based files are retained in the repository for reference and are **not** part of the current implementation.

---

## 👩‍💻 Author

**Sayali Pandav**

GitHub: https://github.com/sayalipandav305

Portfolio: https://sayaliiportfolio.netlify.app/

---

## ⭐ If you found this project helpful, consider giving it a star!
