from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserOut(BaseModel):
    id: str
    username: str
    email: str
    avatar_url: Optional[str] = None
    followers: List[str] = []
    following: List[str] = []

class ReelCreate(BaseModel):
    caption: Optional[str] = ''
    audio_source_reel_id: Optional[str] = None

class ReelOut(BaseModel):
    id: str
    user_id: str
    caption: str
    video_url: str
    audio_url: Optional[str]
    likes: List[str]
    comments: List[dict]
    created_at: datetime
