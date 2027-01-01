import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from auth import get_current_user, user_info
from database import get_db
from models import User

router = APIRouter(prefix="/profile", tags=["profile"])


class ProfileData(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr


class PasswordData(BaseModel):
    current_password: str = Field(min_length=1, max_length=64)
    new_password: str = Field(min_length=8, max_length=64)


@router.put("")
def update_profile(data: ProfileData, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    name = data.name.strip()
    email = data.email.lower()
    if len(name) < 2:
        raise HTTPException(400, "Name is required")
    if db.query(User).filter(User.email == email, User.id != user.id).first():
        raise HTTPException(400, "Email already registered")
    user.name = name
    user.email = email
    db.commit()
    return user_info(user)


@router.put("/password")
def change_password(data: PasswordData, user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    current = data.current_password.encode()
    new = data.new_password.encode()
    if len(current) > 72 or not bcrypt.checkpw(current, user.password_hash.encode()):
        raise HTTPException(400, "Purana password ghalat hai")
    if len(new) > 72:
        raise HTTPException(400, "Password is too long")
    user.password_hash = bcrypt.hashpw(new, bcrypt.gensalt()).decode()
    db.commit()
    return {"message": "Password badal gaya"}