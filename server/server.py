import socket
import threading
import hashlib
from utils.encryption import decrypt_file
from utils.socket_utils import recv_data, send_data
from utils.auth import authenticate
import sys
import os
import base64
import tkinter as tk
from tkinter import filedialog
from dotenv import load_dotenv
import time
import queue
import uuid

load_dotenv()

key_env = os.getenv("AES_KEY")
if not key_env:
    raise ValueError("AES_KEY not found in .env")

KEY = base64.b64decode(key_env)

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
HOST = "0.0.0.0"
PORT = 5001

dialog_queue = queue.Queue()
dialog_results = {}

def request_save_directory(filename):
    req_id = str(uuid.uuid4())
    dialog_queue.put((filename, req_id))
    
    while req_id not in dialog_results:
        time.sleep(0.5)
        
    return dialog_results.pop(req_id)

def handle_client(conn, addr):
    print(f"[+] Connected: {addr}")

    try:
        # AUTH
        creds_raw = recv_data(conn)
        if not creds_raw:
            send_data(conn, b"ERROR")
            return

        username, password = creds_raw.decode().split(":")

        if not authenticate(username, password):
            send_data(conn, b"AUTH_FAIL")
            return

        send_data(conn, b"AUTH_OK")

        # FILE DATA
        filename = recv_data(conn)
        nonce = recv_data(conn)
        encrypted_data = recv_data(conn)
        file_hash = recv_data(conn)
        batch_id = recv_data(conn)

        if filename is None or nonce is None or encrypted_data is None or file_hash is None or batch_id is None:
            send_data(conn, b"ERROR")
            return

        filename = filename.decode()
        file_hash = file_hash.decode()
        batch_id = batch_id.decode()

        # DECRYPT
        try:
            data = decrypt_file(KEY, nonce, encrypted_data)
        except Exception as e:
            print("Decryption error:", e)
            send_data(conn, b"DECRYPT_FAIL")
            return

        # VERIFY
        if hashlib.sha256(data).hexdigest() != file_hash:
            send_data(conn, b"HASH_FAIL")
            return

        # CHOOSE FOLDER NATIVELY
        safe_name = os.path.basename(filename)
        
        global batch_directories
        if 'batch_directories' not in globals():
            batch_directories = {}
            
        if batch_id in batch_directories:
            save_folder = batch_directories[batch_id]
        else:
            save_folder = request_save_directory(safe_name)
            if not save_folder:
                print("[-] Save cancelled by user, defaulting to received_files")
                save_folder = os.path.abspath("received_files")
            batch_directories[batch_id] = save_folder
            
        os.makedirs(save_folder, exist_ok=True)
        final_path = os.path.join(save_folder, safe_name)

        with open(final_path, "wb") as f:
            f.write(data)

        print(f"✅ File saved to {final_path}")

        send_data(conn, b"SUCCESS")

    except Exception as e:
        print("🔥 Server error:", e)
        try:
            send_data(conn, b"ERROR")
        except:
            pass

    finally:
        conn.close()

def start_server():
    server = socket.socket()
    server.bind((HOST, PORT))
    server.settimeout(1.0)
    server.listen(5)

    print(f"[+] Server listening on {HOST}:{PORT}")

    while True:
        try:
            # Process dialog requests in the main thread
            while not dialog_queue.empty():
                filename, req_id = dialog_queue.get_nowait()
                
                root = tk.Tk()
                root.withdraw()
                root.attributes('-topmost', True)
                folder = filedialog.askdirectory(title=f"Save '{filename}' to...")
                root.destroy()
                
                dialog_results[req_id] = folder

            conn, addr = server.accept()
            conn.settimeout(None) # reset timeout for the client connection
            threading.Thread(target=handle_client, args=(conn, addr)).start()
            
        except socket.timeout:
            continue
        except Exception as e:
            print(f"Error in server loop: {e}")
            break

if __name__ == "__main__":
    start_server()