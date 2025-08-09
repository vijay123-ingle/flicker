from fastapi import APIRouter, Depends, HTTPException, status, Form, Header
from .deps import db
from .utils import get_password_hash, verify_password, create_access_token
import pyotp
import os
import jwt
from bson.objectid import ObjectId
from datetime import timedelta

router = APIRouter(prefix='/api/auth')

@router.post('/register')
async def register(username: str = Form(...), email: str = Form(...), password: str = Form(...)):
    existing = await db.users.find_one({'email': email})
    if existing:
        raise HTTPException(status_code=400, detail='Email already registered')
    hashed = get_password_hash(password)
    user = {
        '_id': str(ObjectId()),
        'username': username,
        'email': email,
        'password': hashed,
        'avatar_url': None,
        'followers': [],
        'following': [],
        'mfa_enabled': False,
        'mfa_secret': None,
    }
    await db.users.insert_one(user)
    return {'msg': 'registered'}

@router.post('/login')
async def login(email: str = Form(...), password: str = Form(...)):
    user = await db.users.find_one({'email': email})
    if not user or not verify_password(password, user['password']):
        raise HTTPException(status_code=401, detail='Invalid credentials')
    if user.get('mfa_enabled'):
        pending_payload = {'sub': user['_id'], 'mfa_pending': True}
        token = create_access_token(pending_payload, expires_delta=timedelta(minutes=5))
        return {'mfa_required': True, 'pending_token': token}
    payload = {'sub': user['_id']}
    token = create_access_token(payload)
    return {'access_token': token, 'token_type': 'bearer'}

@router.post('/mfa/generate')
async def mfa_generate(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401)
    token = authorization.split()[1]
    payload = jwt.decode(token, os.getenv('JWT_SECRET', 'secret'), algorithms=["HS256"])
    user_id = payload['sub']
    user = await db.users.find_one({'_id': user_id})
    if not user:
        raise HTTPException(status_code=401)
    secret = pyotp.random_base32()
    await db.users.update_one({'_id': user_id}, {'$set': {'mfa_secret': secret, 'mfa_enabled': False}})
    provisioning_uri = pyotp.totp.TOTP(secret).provisioning_uri(name=user['email'], issuer_name='Flicker')
    return {'provisioning_uri': provisioning_uri, 'secret': secret}

@router.post('/mfa/verify')
async def mfa_verify(code: str = Form(...), pending_token: str = Form(None)):
    if not pending_token:
        raise HTTPException(status_code=400, detail='pending_token required')
    try:
        payload = jwt.decode(pending_token, os.getenv('JWT_SECRET', 'secret'), algorithms=["HS256"])
    except Exception:
        raise HTTPException(status_code=401, detail='Invalid pending token')
    if not payload.get('mfa_pending'):
        raise HTTPException(status_code=401, detail='Not an MFA pending token')
    user_id = payload['sub']
    user = await db.users.find_one({'_id': user_id})
    if not user or not user.get('mfa_secret'):
        raise HTTPException(status_code=400, detail='MFA not configured')
    totp = pyotp.TOTP(user['mfa_secret'])
    if not totp.verify(code):
        raise HTTPException(status_code=400, detail='Invalid MFA code')
    await db.users.update_one({'_id': user_id}, {'$set': {'mfa_enabled': True}})
    token = create_access_token({'sub': user_id})
    return {'access_token': token, 'token_type': 'bearer'}
