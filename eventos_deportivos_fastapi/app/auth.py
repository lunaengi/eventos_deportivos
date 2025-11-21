from datetime import datetime, timedelta
from jose import jwt, JWTError
import os

SECRET = os.getenv('JWT_SECRET','changemeplease')
ALGO = 'HS256'
EXPIRE_MINUTES = 60*24

def create_access_token(data: dict, expires_delta: int = EXPIRE_MINUTES):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=expires_delta)
    to_encode.update({'exp': expire})
    encoded = jwt.encode(to_encode, SECRET, algorithm=ALGO)
    return encoded

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])
        return payload
    except JWTError:
        return None
