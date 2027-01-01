from datetime import datetime, timedelta

import bcrypt

from database import engine, Base, SessionLocal
from models import User, Article, Claim, Evidence, Report

Base.metadata.create_all(engine)
db = SessionLocal()

if db.query(User).first():
    print("Data pehle se mojood hai.")
    raise SystemExit


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


names = ["Admin", "Ali Khan", "Sara Ahmed", "Bilal Hussain", "Ayesha Malik",
         "Hamza Raza", "Fatima Noor", "Usman Tariq", "Zainab Iqbal", "Omar Farooq"]

users = []
for name in names:
    is_admin = name == "Admin"
    users.append(User(
        name=name,
        email=name.split()[0].lower() + "@example.com",
        password_hash=hash_password("Admin@123" if is_admin else "User@123"),
        role="admin" if is_admin else "user",
    ))
db.add_all(users)

# Demo (farzi) data: (title, claim)
samples = [
    ("Lahore smog update", "Air quality in Lahore worsened this week."),
    ("New metro route", "A new metro route will open next year."),
    ("University fee news", "University fees increased by 20 percent."),
    ("Wheat harvest report", "Wheat production reached a record level."),
    ("Internet speed study", "Average internet speed doubled in one year."),
    ("City tree campaign", "One million trees were planted in the city."),
    ("Electricity tariff", "Electricity prices will fall next month."),
    ("Cricket stadium upgrade", "The stadium capacity has increased."),
    ("Health survey", "Most students sleep less than six hours."),
    ("Water supply project", "Clean water now reaches every household."),
    ("Tech exports", "IT exports grew strongly this year."),
    ("School enrolment", "School enrolment is higher than last year."),
]
verdicts = ["Supported", "Contradicted", "Insufficient evidence", "Needs verification"]

for i, (title, claim_text) in enumerate(samples):
    date = datetime.utcnow() - timedelta(days=i * 3)
    owner = users[1] if i < 4 else users[2 + i % 8]  # Ali ke 4 articles
    verdict = verdicts[i % 4]

    article = Article(
        user=owner,
        title=title,
        content=f"{claim_text} This is sample article text for testing.",
        input_type=["text", "file", "url"][i % 3],
        source_url="https://example.com/news" if i % 3 == 2 else None,
        created_at=date,
    )
    claim = Claim(article=article, text=claim_text, verdict=verdict, created_at=date)
    Evidence(
        claim=claim,
        source_url=f"https://example.com/source/{i + 1}",
        passage=f"Sample evidence passage about: {title}.",
        stance="contradicts" if verdict == "Contradicted" else "supports",
        created_at=date,
    )
    Report(
        article=article,
        summary=f"Sample report for '{title}'. Verdict: {verdict}.",
        status="final" if i % 2 == 0 else "draft",
        created_at=date,
    )
    db.add(article)

db.commit()
for model in [User, Article, Claim, Evidence, Report]:
    print(model.__tablename__, db.query(model).count())
db.close()