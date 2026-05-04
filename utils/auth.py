import json
import hashlib

USER_DB = "data/users.json"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    with open(USER_DB, "r") as f:
        return json.load(f)

def authenticate(username, password):
    users = load_users()
    if username in users:
        return users[username] == hash_password(password)
    return False