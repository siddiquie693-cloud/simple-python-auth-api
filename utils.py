import json
import hashlib
import secrets

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def generate_token():
    return secrets.token_hex(32)

def verify_password(input_password, stored_hash):
    return hash_password(input_password ) == stored_hash
