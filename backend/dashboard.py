from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Article, Claim, Evidence, Report, User

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("")
def dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    articles = db.query(Article)
    claims = db.query(Claim).join(Article)
    evidence = db.query(Evidence).join(Claim).join(Article)
    reports = db.query(Report).join(Article)

    # A normal user sees own data, admin sees everything
    if user.role != "admin":
        mine = Article.user_id == user.id
        articles, claims = articles.filter(mine), claims.filter(mine)
        evidence, reports = evidence.filter(mine), reports.filter(mine)

    verdicts = ["Supported", "Contradicted", "Insufficient evidence", "Needs verification"]
    verdict_counts = [{"name": v, "count": claims.filter(Claim.verdict == v).count()} for v in verdicts]
    verdict_counts.append({"name": "No verdict yet", "count": claims.filter(Claim.verdict.is_(None)).count()})

    activity = []
    for kind, query, model, text in [
        ("Article", articles, Article, lambda x: x.title),
        ("Claim", claims, Claim, lambda x: x.text),
        ("Evidence", evidence, Evidence, lambda x: x.passage),
        ("Report", reports, Report, lambda x: x.summary),
    ]:
        for item in query.order_by(model.created_at.desc()).limit(6):
            activity.append({"kind": kind, "text": text(item), "date": item.created_at.isoformat()})
    activity.sort(key=lambda a: a["date"], reverse=True)

    return {
        "totals": {"Articles": articles.count(), "Claims": claims.count(),
                   "Evidence": evidence.count(), "Reports": reports.count()},
        "verdicts": verdict_counts,
        "draft": reports.filter(Report.status == "draft").count(),
        "final": reports.filter(Report.status == "final").count(),
        "activity": activity[:6],
    }