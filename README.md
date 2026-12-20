# SnapSearch AI 📸

### Find yourself in every event photo, automatically.

SnapSearch AI is an AI-powered face recognition platform that helps people find their photos in large shared event albums. Instead of manually scrolling through hundreds of pictures, users can register their face and let AI identify photos in which they appear.

The platform combines face recognition, facial embeddings, vector similarity search, and a modern web interface to make event photo discovery easier.

---

## ✨ Key Features

- **Authentication:** User registration, login, JWT authentication and Google OAuth.
- **Face Registration:** Create a face profile using a reference image.
- **Event Albums:** Create and join shared event albums using album codes.
- **Bulk Photo Upload:** Upload multiple event photographs.
- **Face Detection:** Detect faces in uploaded photographs.
- **Face Embeddings:** Generate numerical facial representations using pretrained face recognition models.
- **Vector Search:** Use Qdrant for similarity-based facial embedding retrieval.
- **Personalized Photo Discovery:** Find photographs matching a registered face.
- **Modern Dashboard:** Manage albums, photos and face profiles through a React interface.

---

## 🧠 How It Works

1. A user creates an account or signs in.
2. The user registers a face using a profile photograph.
3. Event organizers create albums and upload event photographs.
4. The backend processes uploaded images and detects faces.
5. Facial embeddings are generated using a pretrained recognition model.
6. Embeddings are stored and indexed for similarity search.
7. When a user searches for their photos, the system compares their registered face representation against detected faces.
8. Matching photographs are returned to the user.

---

## 🏗️ System Architecture

```text
                 USER
                   |
                   v
          React + TypeScript
                   |
                   v
             FastAPI Backend
                   |
          +--------+--------+
          |        |        |
          v        v        v
       MongoDB  DeepFace  Authentication
          |        |
          |        v
          |   Face Embeddings
          |        |
          |        v
          |      Qdrant
          |        |
          +--------+
                   |
                   v
          Matching Results
                   |
                   v
            User Dashboard
```

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | MongoDB |
| Authentication | JWT, Google OAuth |
| Face Recognition | DeepFace, FaceNet512 |
| Face Detection | RetinaFace |
| Vector Database | Qdrant |
| API Communication | Axios |
| Testing | Pytest |

---

## 📁 Project Structure

```text
SNAPSEARCH/
│
├── backend/
│   └── app/
│       ├── api/
│       │   └── routes/
│       ├── core/
│       ├── db/
│       ├── models/
│       ├── repositories/
│       ├── schemas/
│       ├── services/
│       │   └── vector/
│       └── workers/
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── assets/
│       ├── components/
│       ├── context/
│       ├── pages/
│       ├── services/
│       └── types/
│
├── tests/
│
├── .env.example
└── README.md
```

---

## ⚙️ Getting Started

### Prerequisites

Make sure you have the following installed:

- Python 3.13
- Node.js and npm
- MongoDB
- Qdrant
- Git

### 1. Clone the repository

```bash
git clone https://github.com/sayalipandav305/SNAPSEARCH.git

cd SNAPSEARCH
```

### 2. Backend Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv

source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r backend/requirements.txt
```

Configure the required backend environment variables using the project's environment configuration.

Start the backend:

```bash
uvicorn backend.app.main:app --reload
```

Backend API:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

Frontend:

```text
http://localhost:5173
```

Configure the frontend environment file with the appropriate API base URL and Google OAuth client ID.

---

## 🔐 Environment Configuration

Do not commit real credentials, API keys, database passwords or JWT secrets.

Use local environment files for configuration.

The frontend uses:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_GOOGLE_CLIENT_ID=your_google_client_id
```

Configure backend settings according to the application's configuration module.

---

## 🧪 Testing

Run backend tests from the repository root:

```bash
pytest -v
```

---

## 🚧 Development Roadmap

- [x] FastAPI backend foundation
- [x] JWT authentication
- [x] Google authentication integration
- [x] MongoDB integration
- [x] Face detection processing foundation
- [x] Face embedding service
- [x] Qdrant vector search integration
- [x] React frontend foundation
- [ ] Complete frontend and backend API integration
- [ ] Complete event album workflows
- [ ] Complete photo upload and processing workflows
- [ ] End-to-end face matching validation
- [ ] Improve recognition accuracy and performance
- [ ] Add comprehensive integration testing
- [ ] Production deployment

---

## 🎯 Project Vision

The goal of SnapSearch AI is to simplify event photography discovery through intelligent facial recognition.

Whether it is a college fest, wedding, conference, concert or community gathering, users should be able to find their photographs without manually searching through entire albums.

**One event. Hundreds of photos. Find yours with AI.**

---

## 👩‍💻 Author

**Sayali Pandav**

GitHub: [@sayalipandav305](https://github.com/sayalipandav305)

---

*SnapSearch AI — Making every event photo discoverable.*
