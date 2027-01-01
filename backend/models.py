from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    role = Column(String(20), nullable=False, default="user")  # user ya admin
    created_at = Column(DateTime, default=datetime.utcnow)

    articles = relationship("Article", back_populates="user", cascade="all, delete-orphan")


class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    input_type = Column(String(20), nullable=False, default="text")  # text, file, url
    source_url = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="articles")
    claims = relationship("Claim", back_populates="article", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="article", cascade="all, delete-orphan")


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True)
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False)
    text = Column(Text, nullable=False)
    claim_type = Column(String(20), nullable=False, default="fact")  # fact ya opinion
    verdict = Column(String(40))  # shuru mein khali ho sakta hai
    created_at = Column(DateTime, default=datetime.utcnow)

    article = relationship("Article", back_populates="claims")
    evidence = relationship("Evidence", back_populates="claim", cascade="all, delete-orphan")


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True)
    claim_id = Column(Integer, ForeignKey("claims.id", ondelete="CASCADE"), nullable=False)
    source_url = Column(String(500), nullable=False)
    passage = Column(Text, nullable=False)
    stance = Column(String(20), nullable=False)  # supports ya contradicts
    created_at = Column(DateTime, default=datetime.utcnow)

    claim = relationship("Claim", back_populates="evidence")


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True)
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False)
    summary = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="draft")  # draft ya final
    created_at = Column(DateTime, default=datetime.utcnow)

    article = relationship("Article", back_populates="reports")