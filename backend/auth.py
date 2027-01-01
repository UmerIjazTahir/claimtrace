import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from database import get_db
from models import User

load_dotenv()
SECRET_KEY = os.environ["SECRET_KEY"]

router = APIRouter(prefix="/auth", tags=["auth"])
bearer = HTTPBearer()


class RegisterData(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)


class LoginData(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=64)


def user_info(user):
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role}


def create_token(user):
    expires = datetime.now(timezone.utc) + timedelta(days=1)
    return jwt.encode({"sub": str(user.id), "exp": expires}, SECRET_KEY, algorithm="HS256")


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db),
):
    try:
        data = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Please login again")
    user = db.get(User, int(data["sub"]))
    if not user:
        raise HTTPException(401, "User not found")
    return user


@router.post("/register", status_code=201)
def register(data: RegisterData, db: Session = Depends(get_db)):
    email = data.email.lower()
    name = data.name.strip()
    if len(name) < 2:
        raise HTTPException(400, "Name is required")
    if len(data.password.encode()) > 72:
        raise HTTPException(400, "Password is too long")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(400, "Email already registered")

    hashed = bcrypt.hashpw(data.password.encode(), bcrypt.gensalt()).decode()
    user = User(name=name, email=email, password_hash=hashed, role="user")
    db.add(user)
    db.commit()
    return {"token": create_token(user), "user": user_info(user)}


@router.post("/login")
def login(data: LoginData, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.lower()).first()
    password = data.password.encode()
    if not user or len(password) > 72 or not bcrypt.checkpw(password, user.password_hash.encode()):
        raise HTTPException(401, "Wrong email or password")
    return {"token": create_token(user), "user": user_info(user)}


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return user_info(user)