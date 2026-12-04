from datetime import datetime
from extension import db
import uuid

class Category(db.Model):
    __tablename__ = "categories"
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    name = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    knowledge = db.relationship(
        "Knowledge",
        back_populates="category"
    )

class Knowledge(db.Model):
    __tablename__ = "knowledge"
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    title = db.Column(
        db.String(200),
        nullable=False
    )

    content = db.Column(
        db.Text,    
        nullable=False
    )

    keywords = db.Column(
        db.String(500)
    )

    category_id = db.Column(
        db.String(36),
        db.ForeignKey("categories.id"),
        nullable=False
    )

    category = db.relationship(
        "Category",
        back_populates="knowledge"
    )



class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    question_text = db.Column(
        db.Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )