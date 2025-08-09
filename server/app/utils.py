import os
import uuid
import subprocess
from datetime import datetime, timedelta
from passlib.context import CryptContext
import jwt
from dotenv import load_dotenv
import aiofiles

load_dotenv()

JWT_SECRET = os.getenv('JWT_SECRET', 'secret')
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '1440'))
PWD_CONTEXT = CryptContext(schemes=["bcrypt"], deprecated="auto")

UPLOAD_DIR = os.getenv('UPLOAD_DIR', 'uploads')
VIDEOS_DIR = os.path.join(UPLOAD_DIR, 'videos')
AUDIOS_DIR = os.path.join(UPLOAD_DIR, 'audios')

os.makedirs(VIDEOS_DIR, exist_ok=True)
os.makedirs(AUDIOS_DIR, exist_ok=True)

def get_password_hash(password: str) -> str:
    return PWD_CONTEXT.hash(password)

def verify_password(plain_password, hashed_password) -> bool:
    return PWD_CONTEXT.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm="HS256")
    return encoded_jwt

async def async_save_upload_file(upload_file, dest_path: str):
    async with aiofiles.open(dest_path, 'wb') as out_file:
        content = await upload_file.read()
        await out_file.write(content)

def merge_audio_with_video(video_path: str, audio_path: str, out_path: str):
    cmd = [
        'ffmpeg', '-y', '-i', video_path, '-i', audio_path,
        '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-shortest', out_path
    ]
    subprocess.run(cmd, check=True)

def extract_audio(video_path: str, out_audio_path: str):
    cmd = ['ffmpeg', '-y', '-i', video_path, '-vn', '-acodec', 'copy', out_audio_path]
    subprocess.run(cmd, check=True)
