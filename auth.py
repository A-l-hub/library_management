from passlib.hash import pbkdf2_sha256
from itsdangerous import URLSafeTimedSerializer
from fastapi import Request
import os

SECRET_KEY = "your-secret-key-change-in-production"
serializer = URLSafeTimedSerializer(SECRET_KEY)

def hash_password(password: str) -> str:
    return pbkdf2_sha256.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    return pbkdf2_sha256.verify(password, hashed)

def create_session_token(user_id: int) -> str:
    return serializer.dumps(str(user_id))

def get_current_user(request: Request):
    session_token = request.cookies.get("session")
    if not session_token:
        return None
    try:
        user_id = serializer.loads(session_token, max_age=86400)  # 1 day
        return int(user_id)
    except:
        return None