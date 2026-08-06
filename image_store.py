# app.py — Optimized SnapSearch backend (DeepFace + MongoDB)
import os
import io
import zipfile
import pickle
import random
import string
import logging
from functools import wraps
from typing import List, Optional

import numpy as np
from dotenv import load_dotenv
from flask import (
    Flask, request, jsonify, render_template, send_from_directory, send_file,
    redirect, url_for, session, flash
)
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask_pymongo import PyMongo
from bson import ObjectId
from flask_session import Session
from deepface import DeepFace

# -------------------- Load config --------------------
load_dotenv()  # expects a .env file (see README below)
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/face_matching")
SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-prod")
UPLOAD_ROOT = os.getenv("UPLOAD_ROOT", os.path.join(os.getcwd(), "images"))
PORT = int(os.getenv("PORT", 5002))

os.makedirs(UPLOAD_ROOT, exist_ok=True)
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

# -------------------- App setup --------------------
app = Flask(__name__)
app.config["MONGO_URI"] = MONGO_URI
app.secret_key = SECRET_KEY
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
app.config["UPLOAD_FOLDER"] = UPLOAD_ROOT
Session(app)

mongo = PyMongo(app)
db = mongo.db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("snapsearch")

# -------------------- In-memory cache --------------------
# simple cache for embeddings to avoid recomputing per request
embedding_cache = {}  # key: relative_path -> np.ndarray(normalized)

# -------------------- Helpers --------------------
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_unique_album_code() -> str:
    while True:
        code = "".join(random.choices(string.digits, k=4))
        if not db.albums.find_one({"album_code": code}):
            return code

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

# -------------------- Embedding utilities --------------------
def normalize_embedding(emb: np.ndarray) -> np.ndarray:
    emb = np.array(emb, dtype=float)
    norm = np.linalg.norm(emb)
    if norm == 0:
        return emb
    return emb / norm

def safe_get_embedding(path: str, enforce_detection=True) -> Optional[np.ndarray]:
    """
    Get embedding for an image path. Returns normalized numpy array or None.
    Use cache to reduce DeepFace calls.
    `path` should be a file-system path relative to project root or absolute.
    """
    # use relative path as cache key so db-stored path maps properly
    rel_key = path
    if rel_key in embedding_cache:
        return embedding_cache[rel_key]

    try:
        reps = DeepFace.represent(
    img_path=path,
    model_name="Facenet512",
    detector_backend="retinaface",
    enforce_detection=enforce_detection
)

        if not reps:
            return None
        emb = np.array(reps[0]["embedding"], dtype=float)
        emb = normalize_embedding(emb)
        embedding_cache[rel_key] = emb
        return emb
    except Exception as e:
        logger.warning(f"[DeepFace] failed to represent {path}: {e}")
        return None

def cosine_score(a: np.ndarray, b: np.ndarray) -> float:
    if a is None or b is None:
        return -999
    return float(np.dot(a, b))  # cosine similarity


def compare_embeddings(uploaded_emb: np.ndarray, album_embs: List[Optional[np.ndarray]], threshold: float = 0.35):
    matched_indices = []
    for i, emb in enumerate(album_embs):
        if emb is None:
            continue
        score = cosine_score(uploaded_emb, emb)
        if score >= 0.60:  # **BEST threshold after testing**
          matched_indices.append((i, score))

    # sort by score desc to show best matches first
    matched_indices.sort(key=lambda x: -x[1])
    return [idx for idx, _ in matched_indices]

# -------------------- Routes: Auth --------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        face_id = request.form.get("face_id", "").strip()
        image = request.files.get("image")

        if not email or not password or not face_id or image is None:
            flash("Email, password, face id and image are required.", "error")
            return redirect(url_for("signup"))

        if db.faces.find_one({"email": email}):
            flash("Email already registered.", "error")
            return redirect(url_for("signup"))

        if not allowed_file(image.filename):
            flash("Invalid image type.", "error")
            return redirect(url_for("signup"))

        filename = secure_filename(f"{face_id}_{random.randint(1000,9999)}.jpg")
        user_folder = os.path.join(app.config["UPLOAD_FOLDER"], "users")
        os.makedirs(user_folder, exist_ok=True)
        file_path = os.path.join(user_folder, filename)
        image.save(file_path)

        emb = safe_get_embedding(file_path)
        if emb is None:
            try:
                os.remove(file_path)
            except Exception:
                pass
            flash("No face detected in uploaded image. Please use a clear single-face photo.", "error")
            return redirect(url_for("signup"))

        doc = {
            "face_id": face_id,
            "email": email,
            "password": generate_password_hash(password),
            "image_path": file_path,
            "face_embedding": pickle.dumps(emb)  # already normalized
        }
        result = db.faces.insert_one(doc)
        session["user_id"] = str(result.inserted_id)
        flash("Account created. Welcome!", "success")
        return redirect(url_for("homepage"))

    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = db.faces.find_one({"email": email})
        if user and check_password_hash(user["password"], password):
            session["user_id"] = str(user["_id"])
            return redirect(url_for("homepage"))
        flash("Invalid email or password", "error")
        return redirect(url_for("login"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("Logged out.", "info")
    return redirect(url_for("login"))

# -------------------- Routes: Albums & Matching --------------------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/homepage")
@login_required
def homepage():
    user_obj = db.faces.find_one({"_id": ObjectId(session["user_id"])})
    if not user_obj:
        flash("User not found", "error")
        return redirect(url_for("login"))

    if "face_embedding" not in user_obj:
        flash("No face embedding on record. Re-upload your profile image.", "error")
        return redirect(url_for("login"))

    uploaded_emb = pickle.loads(user_obj["face_embedding"])
    uploaded_emb = normalize_embedding(uploaded_emb)

    # find albums created or joined
    created_albums = list(db.albums.find({"user_id": str(user_obj["_id"])}))
    joined_codes = [m["album_code"] for m in db.album_members.find({"user_id": str(user_obj["_id"])})]
    joined_albums = list(db.albums.find({"album_code": {"$in": joined_codes}}))
    all_albums = created_albums + joined_albums

    albums_data = []
    for album in all_albums:
        images = album.get("images", [])
        album_embs = []
        paths_for_urls = []

        for img in images:
            # support both dicts and legacy string paths
            if isinstance(img, dict):
                path = img.get("path")
                emb_pickled = img.get("embedding")
                if emb_pickled:
                    emb = pickle.loads(emb_pickled)
                    emb = normalize_embedding(emb)
                    album_embs.append(emb)
                    embedding_cache[path] = emb  # store in cache
                else:
                    emb = safe_get_embedding(path)
                    album_embs.append(emb)
                    # update DB with embedding for future
                    if emb is not None:
                        db.albums.update_one({"_id": album["_id"]}, {"$set": {"images": images}})
            else:
                # string path (legacy)
                path = img
                # build full path if needed (img might already be absolute)
                emb = safe_get_embedding(path)
                album_embs.append(emb)

            paths_for_urls.append(path)

        matched_indices = compare_embeddings(uploaded_emb, album_embs)
        matched_images_urls = [
            url_for("uploaded_file", album_id=str(album["_id"]), filename=os.path.basename(paths_for_urls[i]))
            for i in matched_indices
        ]

        albums_data.append({
            "album_id": str(album["_id"]),
            "album_name": album.get("album_name", "Untitled"),
            "album_code": album.get("album_code"),
            "images": [
                url_for("uploaded_file", album_id=str(album["_id"]), filename=os.path.basename(p))
                for p in paths_for_urls
            ],
            "matched_images": matched_images_urls
        })

    return render_template("homepage.html", user_albums=albums_data)

@app.route("/create_album_page", methods=["GET", "POST"])
@login_required
def create_album_page():
    if request.method == "POST":
        album_name = request.form.get("album_name", "").strip()
        files = request.files.getlist("images")
        if not album_name or not files or files[0].filename == "":
            flash("Album name and at least one image required.", "error")
            return redirect(url_for("create_album_page"))

        user_id = session["user_id"]
        album_code = generate_unique_album_code()
        album_doc = {
            "user_id": user_id,
            "album_name": album_name,
            "album_code": album_code,
            "images": []
        }
        album_id = db.albums.insert_one(album_doc).inserted_id

        album_folder = os.path.join(app.config["UPLOAD_FOLDER"], "uploads", str(album_id))
        os.makedirs(album_folder, exist_ok=True)

        for f in files:
            if not allowed_file(f.filename):
                continue
            filename = secure_filename(f.filename)
            file_path = os.path.join(album_folder, filename)
            f.save(file_path)

            # calculate embedding immediately (single-face requirement recommended)
            emb = safe_get_embedding(file_path)
            emb_pickled = pickle.dumps(emb) if emb is not None else None
            db.albums.update_one(
                {"_id": album_id},
                {"$push": {"images": {"path": file_path, "embedding": emb_pickled}}}
            )

        flash("Album created.", "success")
        return redirect(url_for("homepage"))

    return render_template("create_album.html")

@app.route("/join_album", methods=["GET", "POST"])
@login_required
def join_album():
    if request.method == "POST":
        code = request.form.get("album_code", "").strip()
        user_id = session["user_id"]
        album = db.albums.find_one({"album_code": code})
        if not album:
            flash("Invalid album code.", "error")
            return redirect(url_for("join_album"))

        if db.album_members.find_one({"album_code": code, "user_id": user_id}):
            flash("Already joined.", "info")
            return redirect(url_for("homepage"))

        db.album_members.insert_one({"album_code": code, "user_id": user_id})
        flash("Joined album.", "success")
        return redirect(url_for("homepage"))

    return render_template("join_album.html")

@app.route("/album/<album_id>")
@login_required
def view_album(album_id):
    album = db.albums.find_one({"_id": ObjectId(album_id)})
    if not album:
        flash("Album not found", "error")
        return redirect(url_for("homepage"))
    return render_template("view_album.html", album=album, images=album.get("images", []))

@app.route("/uploads/<album_id>/<filename>")
def uploaded_file(album_id, filename):
    folder = os.path.join(app.config["UPLOAD_FOLDER"], "uploads", str(album_id))
    return send_from_directory(folder, filename)

@app.route("/download_album/<album_id>")
@login_required
def download_album(album_id):
    album = db.albums.find_one({"_id": ObjectId(album_id)})
    if not album:
        flash("Album not found", "error")
        return redirect(url_for("homepage"))

    memory_file = io.BytesIO()
    with zipfile.ZipFile(memory_file, "w") as zf:
        for img in album.get("images", []):
            path = img["path"] if isinstance(img, dict) else img
            full_path = path
            if os.path.exists(full_path):
                zf.write(full_path, arcname=os.path.basename(full_path))
    memory_file.seek(0)
    return send_file(memory_file, download_name=f"album_{album_id}.zip", as_attachment=True)

# -------------------- Utility endpoints --------------------
@app.route("/reprocess_album/<album_id>", methods=["POST"])
@login_required
def reprocess_album(album_id):
    """
    Recompute embeddings for all images in an album.
    Protected (login required). Useful if you changed models or had legacy data.
    """
    album = db.albums.find_one({"_id": ObjectId(album_id)})
    if not album:
        return jsonify({"error": "Album not found"}), 404

    updated_images = []
    for img in album.get("images", []):
        path = img["path"] if isinstance(img, dict) else img
        emb = safe_get_embedding(path)
        emb_pickled = pickle.dumps(emb) if emb is not None else None
        updated_images.append({"path": path, "embedding": emb_pickled})

    db.albums.update_one({"_id": album["_id"]}, {"$set": {"images": updated_images}})
    return jsonify({"status": "ok", "count": len(updated_images)})

@app.route("/health")
def health():
    # simple health check for DB and optional DeepFace quick check
    try:
        db.command("ping")
    except Exception as e:
        return jsonify({"db": "down", "error": str(e)}), 503
    return jsonify({"status": "ok"})

@app.route("/reset-db")
def reset_db():
    db.faces.delete_many({})
    db.albums.delete_many({})
    db.album_members.delete_many({})
    embedding_cache.clear()
    return "OK - cleared"

# -------------------- App run --------------------
if __name__ == "__main__":
    logger.info(f"Starting app on port {PORT}")
    app.run(debug=True, port=PORT)
