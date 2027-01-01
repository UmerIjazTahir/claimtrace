from datetime import date, datetime, time, timedelta
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from articles import own_article
from auth import get_current_user
from claims import own_claim
from database import get_db
from models import Article, Claim, Evidence, Report, User

reports_router = APIRouter(prefix="/reports", tags=["reports"])
evidence_router = APIRouter(prefix="/evidence", tags=["evidence"])


class ReportData(BaseModel):
    article_id: int
    summary: str = Field(min_length=10, max_length=5000)
    status: Literal["draft", "final"] = "draft"


class EvidenceData(BaseModel):
    claim_id: int
    source_url: str = Field(min_length=10, max_length=500)
    passage: str = Field(min_length=10, max_length=3000)
    stance: Literal["supports", "contradicts"]


def report_dict(r):
    return {"id": r.id, "article_id": r.article_id, "article_title": r.article.title,
            "summary": r.summary, "status": r.status, "created_at": r.created_at.isoformat()}


def evidence_dict(e):
    return {"id": e.id, "claim_id": e.claim_id, "claim_text": e.claim.text,
            "source_url": e.source_url, "passage": e.passage, "stance": e.stance,
            "created_at": e.created_at.isoformat()}


def clean_report(data, user, db):
    own_article(data.article_id, user, db)
    values = data.model_dump()
    values["summary"] = data.summary.strip()
    if len(values["summary"]) < 10:
        raise HTTPException(400, "Summary bohat chhoti hai")
    return values


def clean_evidence(data, user, db):
    own_claim(data.claim_id, user, db)
    values = data.model_dump()
    values["source_url"] = data.source_url.strip()
    values["passage"] = data.passage.strip()
    if not values["source_url"].startswith(("http://", "https://")):
        raise HTTPException(400, "URL http:// ya https:// se shuru ho")
    if len(values["passage"]) < 10:
        raise HTTPException(400, "Passage bohat chhota hai")
    return values


def own_report(report_id, user, db):
    report = db.get(Report, report_id)
    if not report or report.article.user_id != user.id:
        raise HTTPException(404, "Report not found")
    return report


def own_evidence(evidence_id, user, db):
    item = db.get(Evidence, evidence_id)
    if not item or item.claim.article.user_id != user.id:
        raise HTTPException(404, "Evidence not found")
    return item


def by_date(query, column, date_from, date_to):
    if date_from:
        query = query.filter(column >= datetime.combine(date_from, time.min))
    if date_to:
        query = query.filter(column < datetime.combine(date_to + timedelta(days=1), time.min))
    return query


@reports_router.get("")
def list_reports(search: str = "", status: str = "",
                 date_from: Optional[date] = None, date_to: Optional[date] = None,
                 user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Report).join(Article).filter(Article.user_id == user.id)
    if search:
        query = query.filter(Report.summary.contains(search) | Article.title.contains(search))
    if status:
        query = query.filter(Report.status == status)
    query = by_date(query, Report.created_at, date_from, date_to)
    return [report_dict(r) for r in query.order_by(Report.created_at.desc()).all()]


@reports_router.post("", status_code=201)
def add_report(data: ReportData, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    report = Report(**clean_report(data, user, db))
    db.add(report)
    db.commit()
    return report_dict(report)


@reports_router.get("/{report_id}")
def view_report(report_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return report_dict(own_report(report_id, user, db))


@reports_router.put("/{report_id}")
def edit_report(report_id: int, data: ReportData,
                user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    report = own_report(report_id, user, db)
    for key, value in clean_report(data, user, db).items():
        setattr(report, key, value)
    db.commit()
    db.refresh(report)
    return report_dict(report)


@reports_router.delete("/{report_id}")
def delete_report(report_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(own_report(report_id, user, db))
    db.commit()
    return {"message": "Report delete ho gayi"}


@evidence_router.get("")
def list_evidence(search: str = "", stance: str = "",
                  date_from: Optional[date] = None, date_to: Optional[date] = None,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Evidence).join(Claim).join(Article).filter(Article.user_id == user.id)
    if search:
        query = query.filter(Evidence.passage.contains(search) | Claim.text.contains(search))
    if stance:
        query = query.filter(Evidence.stance == stance)
    query = by_date(query, Evidence.created_at, date_from, date_to)
    return [evidence_dict(e) for e in query.order_by(Evidence.created_at.desc()).all()]


@evidence_router.post("", status_code=201)
def add_evidence(data: EvidenceData, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = Evidence(**clean_evidence(data, user, db))
    db.add(item)
    db.commit()
    return evidence_dict(item)


@evidence_router.get("/{evidence_id}")
def view_evidence(evidence_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return evidence_dict(own_evidence(evidence_id, user, db))


@evidence_router.put("/{evidence_id}")
def edit_evidence(evidence_id: int, data: EvidenceData,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = own_evidence(evidence_id, user, db)
    for key, value in clean_evidence(data, user, db).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return evidence_dict(item)


@evidence_router.delete("/{evidence_id}")
def delete_evidence(evidence_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(own_evidence(evidence_id, user, db))
    db.commit()
    return {"message": "Evidence delete ho gayi"}