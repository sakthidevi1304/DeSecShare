"""DeSecShare demo: authenticated encryption split across local simulated nodes."""

import base64
import math
import os
from pathlib import Path
from io import BytesIO

from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.utils import secure_filename
from Cryptodome.Cipher import AES
from Cryptodome.Random import get_random_bytes


BASE_DIR = Path(__file__).resolve().parent
NODE_DIRECTORIES = [BASE_DIR / "simulated_nodes" / f"node_{i}" for i in range(1, 4)]
NUM_NODES = len(NODE_DIRECTORIES)
MAX_UPLOAD_MB = int(os.environ.get("DESECSHARE_MAX_UPLOAD_MB", "50"))

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024


def _chunk_path(node_dir, filename, index):
    """Build a chunk path only from a sanitized basename and numeric index."""
    return node_dir / f"{filename}.chunk{index}"


def encrypt_and_split(file_data, filename, file_key):
    """Encrypt with AES-256-GCM and distribute the authenticated package."""
    key = base64.b64decode(file_key, validate=True)
    if len(key) != 32:
        raise ValueError("Invalid file key")

    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(file_data)
    encrypted_data = cipher.nonce + tag + ciphertext
    chunk_size = math.ceil(len(encrypted_data) / NUM_NODES)
    chunks = [encrypted_data[i:i + chunk_size] for i in range(0, len(encrypted_data), chunk_size)]

    # Remove only this upload's previous chunks from the known node directories.
    for node_dir in NODE_DIRECTORIES:
        for index in range(NUM_NODES):
            path = _chunk_path(node_dir, filename, index)
            if path.exists():
                path.unlink()

    for index, chunk in enumerate(chunks):
        node_dir = NODE_DIRECTORIES[index % NUM_NODES]
        node_dir.mkdir(parents=True, exist_ok=True)
        _chunk_path(node_dir, filename, index).write_bytes(chunk)


def reassemble_and_decrypt(filename, file_key):
    """Read the indexed chunks and reject invalid keys or modified ciphertext."""
    try:
        key = base64.b64decode(file_key, validate=True)
        if len(key) != 32:
            return None

        chunks = []
        for index in range(NUM_NODES):
            path = _chunk_path(NODE_DIRECTORIES[index % NUM_NODES], filename, index)
            if not path.is_file():
                return None
            chunks.append(path.read_bytes())
        encrypted_data = b"".join(chunks)
        nonce, tag, ciphertext = encrypted_data[:16], encrypted_data[16:32], encrypted_data[32:]
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        return cipher.decrypt_and_verify(ciphertext, tag)
    except (ValueError, OSError, TypeError):
        return None


def _request_filename(value):
    """Return a safe basename, rejecting empty or transformed path values."""
    if not isinstance(value, str) or not value:
        return None
    safe_name = secure_filename(value)
    if not safe_name or safe_name != value or value in {".", ".."}:
        return None
    return safe_name


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    uploaded_file = request.files["file"]
    filename = secure_filename(uploaded_file.filename or "")
    if not filename:
        return jsonify({"error": "Please select a file with a valid filename"}), 400

    file_data = uploaded_file.read()
    file_key = base64.b64encode(get_random_bytes(32)).decode("ascii")
    encrypt_and_split(file_data, filename, file_key)
    return jsonify({
        "message": f'File "{filename}" encrypted and distributed successfully!',
        "filename": filename,
        "key": file_key,
    }), 200


@app.route("/download", methods=["POST"])
def download_file():
    data = request.get_json(silent=True) or {}
    filename = _request_filename(data.get("filename"))
    file_key = data.get("key")
    if not filename or not isinstance(file_key, str) or not file_key:
        return jsonify({"error": "A valid filename and key are required"}), 400

    file_data = reassemble_and_decrypt(filename, file_key)
    if file_data is None:
        return jsonify({"error": "Invalid key or file chunks missing"}), 404
    return send_file(BytesIO(file_data), as_attachment=True, download_name=filename)


@app.route("/preview", methods=["POST"])
def preview_file():
    data = request.get_json(silent=True) or {}
    filename = _request_filename(data.get("filename"))
    file_key = data.get("key")
    if not filename or not isinstance(file_key, str) or not file_key:
        return jsonify({"error": "A valid filename and key are required"}), 400

    file_data = reassemble_and_decrypt(filename, file_key)
    if file_data is None:
        return jsonify({"error": "Invalid key or file chunks missing"}), 404
    try:
        content = file_data.decode("utf-8")[:2000]
    except UnicodeDecodeError:
        content = "[Cannot preview this file type. It is not a text file.]"
    return jsonify({"content": content}), 200


@app.route("/admin/files", methods=["GET"])
def get_admin_files():
    # The demo admin listing is local-only; do not expose file names remotely.
    if request.remote_addr not in {"127.0.0.1", "::1"}:
        return jsonify({"error": "Admin listing is only available locally"}), 403
    all_files = []
    for node_dir in NODE_DIRECTORIES:
        node_files = sorted(path.name for path in node_dir.glob("*.chunk*")) if node_dir.exists() else []
        all_files.append({"name": node_dir.name, "files": node_files})
    return jsonify({"files": all_files}), 200


@app.errorhandler(413)
def upload_too_large(_error):
    return jsonify({"error": f"File is too large. The limit is {MAX_UPLOAD_MB} MB."}), 413


if __name__ == "__main__":
    for node_dir in NODE_DIRECTORIES:
        node_dir.mkdir(parents=True, exist_ok=True)
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)
