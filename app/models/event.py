import uuid
from extension import db
from  datetime import datetime, timezone

# JUNCTION TABLE

events_event_categories = db.Table(
    "events_event_categories",
    db.Column(
        "event_id", 
        db.String(36), 
        db.ForeignKey("events.id"), 
        primary_key=True
    ),
    db.Column(
        "even_category_id",
        db.String(36),
        db.ForeignKey("event_categories.id"),
        primary_key=True,
    ),
)


class Event(db.Model):
    __tablename__ = "events"
    id = db.Column(
        db.String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    title = db.Column(db.String(100), nullable=False, index=True)
    image_url = db.Column(db.Text, nullable=True)
    public_id = db.Column(db.Text, nullable=True)
    
    description = db.Column(db.Text, nullable=False)
    schedules = db.relationship("Schedule", back_populates="event", cascade="all, delete-orphan")
    
    user_id = db.Column(db.String(36), db.ForeignKey('users.id', ondelete="CASCADE"), nullable=False, index=True)
    user = db.relationship("User", back_populates="events")
    
    created_at = db.Column(
        db.DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc), 
        nullable=False
    )
    
    updated_at = db.Column(
        db.DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc), 
        onupdate=lambda: datetime.now(timezone.utc), 
        nullable=False
    )
    
    event_categories = db.relationship(
        "EventCategory",
        secondary=events_event_categories,
        back_populates="events",
        lazy="subquery",  # Loads categories efficiently when querying orders
    )
    

class Schedule(db.Model):
    __tablename__ = "schedules"
    id = db.Column(
        db.String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    
    location = db.Column(db.String(100), nullable=False)
    location_link = db.Column(db.Text, nullable=False)

    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    
    event_id = db.Column(db.String(36), db.ForeignKey('events.id', ondelete="CASCADE"), nullable=False, index=True)
    event = db.relationship("Event", back_populates="schedules")
    

    def __repr__(self):
        return f"<Schedule {self.location} ({self.start_date} at {self.time})>"
    
class EventCategory(db.Model):
    __tablename__ = "event_categories"
    id = db.Column(
        db.String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    name = db.Column(db.String(50), unique=True, nullable=False)

    events = db.relationship(
        "Event",
        secondary=events_event_categories,
        back_populates="event_categories"
    )
    
    
    
    
#### === Assumption for booking ==####

class Book(db.Model):
    __tablename__ = "books"
    id = db.Column(
        db.String(36), 
        primary_key=True, 
        default=lambda: str(uuid.uuid4())
    )
    
    number_of_clicked = db.Column(db.Integer, nullable=True)
    
    