from datetime import date, datetime, time, timedelta
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import or_
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Article, User

router = APIRouter(prefix="/articles", tags=["articles"])


class ArticleData(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    content: str = Field(min_length=10, max_length=20000)
    input_type: Literal["text", "file", "url"] = "text"
    source_url: Optional[str] = Field(default=None, max_length=500)


def clean(data):
    values = data.model_dump()
    values["title"] = data.title.strip()
    values["content"] = data.content.strip()
    values["source_url"] = (data.source_url or "").strip() or None
    if len(values["title"]) < 3 or len(values["content"]) < 10:
        raise HTTPException(400, "Title ya content bohat chhota hai")
    url = values["source_url"]
    if url and not url.startswith(("http://", "https://")):
        raise HTTPException(400, "URL http:// ya https:// se shuru ho")
    if data.input_type == "url" and not url:
        raise HTTPException(400, "Source URL likhen")
    return values


def to_dict(a):
    return {"id": a.id, "title": a.title, "content": a.content, "input_type": a.input_type,
            "source_url": a.source_url, "created_at": a.created_at.isoformat()}


def own_article(article_id, user, db):
    article = db.get(Article, article_id)
    if not article or article.user_id != user.id:
        raise HTTPException(404, "Article not found")
    return article


@router.get("")
def list_articles(search: str = "", input_type: str = "",
                  date_from: Optional[date] = None, date_to: Optional[date] = None,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Article).filter(Article.user_id == user.id)
    if search:
        query = query.filter(or_(Article.title.contains(search), Article.content.contains(search)))
    if input_type:
        query = query.filter(Article.input_type == input_type)
    if date_from:
        query = query.filter(Article.created_at >= datetime.combine(date_from, time.min))
    if date_to:
        query = query.filter(Article.created_at < datetime.combine(date_to + timedelta(days=1), time.min))
    return [to_dict(a) for a in query.order_by(Article.created_at.desc()).all()]


@router.post("", status_code=201)
def add_article(data: ArticleData, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    article = Article(user_id=user.id, **clean(data))
    db.add(article)
    db.commit()
    return to_dict(article)


@router.get("/{article_id}")
def view_article(article_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return to_dict(own_article(article_id, user, db))


@router.put("/{article_id}")
def edit_article(article_id: int, data: ArticleData,
                 user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    article = own_article(article_id, user, db)
    for key, value in clean(data).items():
        setattr(article, key, value)
    db.commit()
    return to_dict(article)


@router.delete("/{article_id}")
def delete_article(article_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(own_article(article_id, user, db))
    db.commit()
    return {"message": "Article delete ho gaya"}