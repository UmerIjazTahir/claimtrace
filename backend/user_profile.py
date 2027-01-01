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


@router.put("")
def update_profile(
    data: ProfileData,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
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