import socket
import os
from utils.socket_utils import send_data, recv_data

SERVER_IP = "127.0.0.1"
PORT = 5001

def send_encrypted_file(filename, encrypted_filepath, nonce, file_hash, username, password, batch_id):
    with open(encrypted_filepath, "rb") as f:
        encrypted = f.read()

    sock = socket.socket()
    sock.connect((SERVER_IP, PORT))

    send_data(sock, f"{username}:{password}".encode())
        
    response = recv_data(sock)

    if response is None:
        sock.close()
        return "NO_RESPONSE"

    if response == b"AUTH_FAIL":
        sock.close()
        return "AUTH_FAIL"

    if response != b"AUTH_OK":
        sock.close()
        return "ERROR"

    send_data(sock, os.path.basename(filename).encode())
    send_data(sock, nonce)
    send_data(sock, encrypted)
    send_data(sock, file_hash.encode())
    send_data(sock, batch_id.encode())

    result = recv_data(sock)

    if result is None:
        sock.close()
        return "NO_RESPONSE"

    response = result.decode().strip()
    sock.close()

    return response