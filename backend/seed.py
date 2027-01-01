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

users = [User(
    name=name,
    email=name.split()[0].lower() + "@example.com",
    password_hash=hash_password("Admin@123" if name == "Admin" else "User@123"),
    role="admin" if name == "Admin" else "user",
) for name in names]
db.add_all(users)

# (title, claim, verdict, evidence passage, stance) - sab farzi demo data
samples = [
    ("Noorpur air quality worsens", "Noorpur's air quality worsened this week.", "Supported",
     "City monitor readings were higher on five of the last seven days.", "supports"),
    ("New bus route announced", "The new bus route will open in March.", "Needs verification",
     "A council notice mentions the route and gives March as a tentative month.", "supports"),
    ("College fee increase", "Noorpur College raised fees by 20 percent.", "Contradicted",
     "The published fee schedule shows an increase of 8 percent.", "contradicts"),
    ("Record wheat harvest", "The district had its largest wheat harvest ever.", "Insufficient evidence",
     "This year's total is reported, but older records are missing.", "supports"),
    ("Internet speed survey", "Average internet speed doubled in one year.", "Contradicted",
     "The survey tables show a rise of about 30 percent.", "contradicts"),
    ("Tree planting drive", "Volunteers planted 5,000 trees last month.", "Supported",
     "The parks office register lists just over 5,000 saplings.", "supports"),
    ("Power tariff rumour", "Electricity prices will be cut next month.", "Insufficient evidence",
     "A local post repeats the claim but names no official source.", "supports"),
    ("Stadium renovation", "The stadium now seats 10,000 more people.", "Needs verification",
     "The contractor's brochure states the figure without a seating plan.", "supports"),
    ("Student sleep poll", "Most polled students sleep under six hours.", "Supported",
     "In the poll results, 62 percent answered less than six hours.", "supports"),
    ("Clean water project", "Every household now gets filtered water.", "Contradicted",
     "The project update says two neighbourhoods are still not connected.", "contradicts"),
    ("Software exports rise", "Local software exports grew this year.", "Supported",
     "The trade office summary shows higher receipts than last year.", "supports"),
    ("School enrolment figures", "School enrolment is higher than last year.", "Needs verification",
     "Only half of the schools have submitted their figures.", "supports"),
]

for i, (title, claim_text, verdict, passage, stance) in enumerate(samples):
    date = datetime.utcnow() - timedelta(days=i * 3)
    owner = users[1] if i < 6 else users[i - 4]
    input_type = ["text", "file", "url"][i % 3]

    article = Article(
        user=owner,
        title=title,
        content=f"{claim_text} The statement was shared widely in Noorpur and readers asked for a check.",
        input_type=input_type,
        source_url=f"https://example.com/news/{i + 1}" if input_type == "url" else None,
        created_at=date,
    )
    claim = Claim(article=article, text=claim_text, verdict=verdict, created_at=date)
    Evidence(claim=claim, source_url=f"https://example.com/source/{i + 1}",
             passage=passage, stance=stance, created_at=date)
    Report(article=article, summary=f"{verdict}: {passage}",
           status="final" if i % 2 == 0 else "draft", created_at=date)
    db.add(article)

db.commit()
for model in [User, Article, Claim, Evidence, Report]:
    print(model.__tablename__, db.query(model).count())
db.close()