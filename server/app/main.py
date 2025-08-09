import os
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from .deps import db, get_current_user
from .auth import router as auth_router
from .utils import VIDEOS_DIR, AUDIOS_DIR, merge_audio_with_video, extract_audio
from bson.objectid import ObjectId
from datetime import datetime
import uuid

app = FastAPI()
app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv('FRONTEND_URL', 'http://localhost:3000')],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = os.getenv('UPLOAD_DIR', 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(VIDEOS_DIR, exist_ok=True)
os.makedirs(AUDIOS_DIR, exist_ok=True)
app.mount('/uploads', StaticFiles(directory=UPLOAD_DIR), name='uploads')

@app.post('/api/reels/upload')
async def upload_reel(file: UploadFile = File(...), caption: str = Form(''), audio_source_reel_id: str = Form(None), user=Depends(get_current_user)):
    user_id = user['_id']
    filename = f"{uuid.uuid4().hex}_{file.filename}"
    temp_path = os.path.join(VIDEOS_DIR, 'temp_' + filename)

    contents = await file.read()
    with open(temp_path, 'wb') as f:
        f.write(contents)

    final_video_path = os.path.join(VIDEOS_DIR, filename)

    audio_url = None
    if audio_source_reel_id:
        src = await db.reels.find_one({'_id': audio_source_reel_id})
        if not src:
            os.rename(temp_path, final_video_path)
        else:
            src_audio_path = src.get('audio_path')
            if not src_audio_path:
                os.rename(temp_path, final_video_path)
            else:
                out_path = final_video_path
                merge_audio_with_video(temp_path, src_audio_path, out_path)
                audio_filename = f"{uuid.uuid4().hex}_audio.m4a"
                audio_out = os.path.join(AUDIOS_DIR, audio_filename)
                try:
                    extract_audio(out_path, audio_out)
                    audio_url = f"/uploads/audios/{audio_filename}"
                except Exception:
                    audio_url = None
                os.remove(temp_path)
    else:
        os.rename(temp_path, final_video_path)
        audio_filename = f"{uuid.uuid4().hex}_audio.m4a"
        audio_out = os.path.join(AUDIOS_DIR, audio_filename)
        try:
            extract_audio(final_video_path, audio_out)
            audio_url = f"/uploads/audios/{audio_filename}"
        except Exception:
            audio_url = None

    reel_doc = {
        '_id': str(ObjectId()),
        'user_id': user_id,
        'caption': caption,
        'video_path': f"/uploads/videos/{os.path.basename(final_video_path)}",
        'audio_path': audio_url,
        'likes': [],
        'comments': [],
        'created_at': datetime.utcnow()
    }
    await db.reels.insert_one(reel_doc)
    return {'reel': reel_doc}

@app.get('/api/reels')
async def list_reels(skip: int = 0, limit: int = 20):
    cursor = db.reels.find().sort('created_at', -1).skip(skip).limit(limit)
    items = []
    async for r in cursor:
        items.append(r)
    return {'items': items}

@app.post('/api/reels/{reel_id}/like')
async def like_reel(reel_id: str, user=Depends(get_current_user)):
    uid = user['_id']
    reel = await db.reels.find_one({'_id': reel_id})
    if not reel:
        raise HTTPException(status_code=404)
    if uid in reel.get('likes', []):
        await db.reels.update_one({'_id': reel_id}, {'$pull': {'likes': uid}})
        return {'liked': False}
    else:
        await db.reels.update_one({'_id': reel_id}, {'$push': {'likes': uid}})
        return {'liked': True}

@app.post('/api/reels/{reel_id}/comment')
async def comment_reel(reel_id: str, text: str = Form(...), user=Depends(get_current_user)):
    uid = user['_id']
    comment = {'user_id': uid, 'text': text, 'created_at': datetime.utcnow()}
    await db.reels.update_one({'_id': reel_id}, {'$push': {'comments': comment}})
    return {'ok': True}

@app.get('/api/users/{user_id}')
async def get_profile(user_id: str):
    user = await db.users.find_one({'_id': user_id}, {'password': 0, 'mfa_secret': 0})
    if not user:
        raise HTTPException(status_code=404)
    reels = []
    async for r in db.reels.find({'user_id': user_id}).sort('created_at', -1):
        reels.append(r)
    user['reels'] = reels
    return user
