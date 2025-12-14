from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="customer")  # customer, receptionist, admin

    reservations = db.relationship("Reservation", backref="user", lazy=True)
    feedbacks = db.relationship("Feedback", backref="user", lazy=True)


class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(10), unique=True, nullable=False)
    type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price_per_night = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="available")  # available, occupied, cleaning

    reservations = db.relationship("Reservation", backref="room", lazy=True)
    feedbacks = db.relationship("Feedback", backref="room", lazy=True)
    inventory_items = db.relationship("InventoryItem", backref="room", lazy=True)


class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("room.id"), nullable=False)

    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="booked")  # booked, checked_in, checked_out


class InventoryItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=0)
    room_id = db.Column(db.Integer, db.ForeignKey("room.id"), nullable=True)  # None = general hotel stock


class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)  # 1–5
    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("room.id"), nullable=False)


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(255), nullable=False)
    reserved_time = db.Column(db.DateTime, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    
    role_target = db.Column(db.String(20), nullable=False)  # receptionist, admin
    notification_type = db.Column(db.String(50), nullable=False, default="booking")  # booking, check_in, check_out, cleaning, done_cleaning
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)  # customer making the booking
    reservation_id = db.Column(db.Integer, db.ForeignKey("reservation.id"), nullable=True)
    
    user = db.relationship("User", backref="notifications")
    reservation = db.relationship("Reservation", backref="notifications")
