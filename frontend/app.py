from flask import Flask, request, render_template, jsonify
import os
import socket
import base64
import io
import qrcode
from client.client import send_encrypted_file
from dotenv import load_dotenv

load_dotenv()
key_env = os.getenv("AES_KEY")
if not key_env:
    raise ValueError("AES_KEY not found in .env")

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

@app.route("/", methods=["GET"])
def index():
    client_ip = request.remote_addr
    is_local = client_ip in ["127.0.0.1", "::1"]
    
    if is_local:
        lan_ip = get_lan_ip()
        url = f"http://{lan_ip}:5000"
        
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        qr_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
        
        return render_template("index.html", qr_code=qr_b64, url=url, is_local=True)
    
    # Pass AES key to frontend for E2E encryption
    return render_template("index.html", is_local=False, aes_key=key_env)

@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"status": "error", "message": "No file part"}), 400
        
    file = request.files["file"]
    original_filename = request.form.get("filename", "unknown")
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    nonce_b64 = request.form.get("nonce", "")
    file_hash = request.form.get("hash", "")
    batch_id = request.form.get("batch_id", "default")

    if file.filename == "" or not nonce_b64 or not file_hash:
        return jsonify({"status": "error", "message": "Missing file or encryption parameters"}), 400

    try:
        nonce = base64.b64decode(nonce_b64)
    except Exception:
        return jsonify({"status": "error", "message": "Invalid nonce format"}), 400

    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)
    
    try:
        response = send_encrypted_file(original_filename, path, nonce, file_hash, username, password, batch_id)
        if response == "SUCCESS":
            return jsonify({"status": "success", "message": "Sent successfully"})
        elif response == "AUTH_FAIL":
            return jsonify({"status": "error", "message": "Invalid username or password"}), 401
        elif response == "HASH_FAIL":
            return jsonify({"status": "error", "message": "Integrity check failed"})
        elif response == "DECRYPT_FAIL":
            return jsonify({"status": "error", "message": "Decryption failed"})
        elif response == "NO_RESPONSE":
            return jsonify({"status": "error", "message": "No response from server"})
        else:
            return jsonify({"status": "error", "message": f"Unknown response: {response}"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)