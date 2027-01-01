from datetime import date, datetime, time, timedelta
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from articles import own_article
from auth import get_current_user
from database import get_db
from models import Article, Claim, User

router = APIRouter(prefix="/claims", tags=["claims"])

Verdict = Literal["", "Supported", "Contradicted", "Insufficient evidence", "Needs verification"]


class ClaimData(BaseModel):
    article_id: int
    text: str = Field(min_length=5, max_length=1000)
    claim_type: Literal["fact", "opinion"] = "fact"
    verdict: Verdict = ""


def clean(data, user, db):
    own_article(data.article_id, user, db)  # the article must belong to this user
    values = data.model_dump()
    values["text"] = data.text.strip()
    values["verdict"] = data.verdict or None
    if len(values["text"]) < 5:
        raise HTTPException(400, "Claim is too short")
    return values


def to_dict(c):
    return {"id": c.id, "article_id": c.article_id, "article_title": c.article.title,
            "text": c.text, "claim_type": c.claim_type, "verdict": c.verdict or "",
            "created_at": c.created_at.isoformat()}


def own_claim(claim_id, user, db):
    claim = db.get(Claim, claim_id)
    if not claim or claim.article.user_id != user.id:
        raise HTTPException(404, "Claim not found")
    return claim


@router.get("")
def list_claims(search: str = "", verdict: str = "", claim_type: str = "",
                date_from: Optional[date] = None, date_to: Optional[date] = None,
                user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Claim).join(Article).filter(Article.user_id == user.id)
    if search:
        query = query.filter(Claim.text.contains(search))
    if verdict:
        query = query.filter(Claim.verdict == verdict)
    if claim_type:
        query = query.filter(Claim.claim_type == claim_type)
    if date_from:
        query = query.filter(Claim.created_at >= datetime.combine(date_from, time.min))
    if date_to:
        query = query.filter(Claim.created_at < datetime.combine(date_to + timedelta(days=1), time.min))
    return [to_dict(c) for c in query.order_by(Claim.created_at.desc()).all()]


@router.post("", status_code=201)
def add_claim(data: ClaimData, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    claim = Claim(**clean(data, user, db))
    db.add(claim)
    db.commit()
    return to_dict(claim)


@router.get("/{claim_id}")
def view_claim(claim_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return to_dict(own_claim(claim_id, user, db))


@router.put("/{claim_id}")
def edit_claim(claim_id: int, data: ClaimData,
               user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    claim = own_claim(claim_id, user, db)
    for key, value in clean(data, user, db).items():
        setattr(claim, key, value)
    db.commit()
    db.refresh(claim)
    return to_dict(claim)


@router.delete("/{claim_id}")
def delete_claim(claim_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(own_claim(claim_id, user, db))
    db.commit()
    return {"message": "Claim deleted"}