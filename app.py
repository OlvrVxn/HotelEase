from datetime import datetime
from flask import Flask, render_template, redirect, url_for, flash, session, request
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Room, Reservation, InventoryItem, Feedback, Notification
from forms import RegisterForm, LoginForm, ReservationForm, FeedbackForm, InventoryForm, RoomForm


app = Flask(__name__)
app.config['SECRET_KEY'] = "change_this_secret_key"
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///hotel.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)


# ============ SIMPLE AUTH ============

def current_user():
    email = session.get("user_email")
    if not email:
        return None
    return User.query.filter_by(email=email).first()


def login_required(role_list=None):
    def decorator(fn):
        def wrapper(*args, **kwargs):
            user = current_user()
            if not user:
                flash("Please login first.", "warning")
                return redirect(url_for("login"))
            if role_list and user.role not in role_list:
                flash("You are not allowed to access this page.", "danger")
                return redirect(url_for("index"))
            return fn(*args, **kwargs)
        wrapper.__name__ = fn.__name__
        return wrapper
    return decorator


# ============ TEMPLATE CONTEXT ============

@app.context_processor
def inject_current_user():
    return dict(current_user=current_user)


# ============ AUTH ROUTES ============

@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash("Email already registered.", "danger")
            return redirect(url_for("register"))

        hashed = generate_password_hash(form.password.data)
        user = User(
            fullname=form.fullname.data,
            email=form.email.data,
            password=hashed,
            role=form.role.data or "customer"
        )
        db.session.add(user)
        db.session.commit()
        flash("Account created. You can now login.", "success")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if not user or not check_password_hash(user.password, form.password.data):
            flash("Invalid email or password.", "danger")
            return redirect(url_for("login"))
        session["user_email"] = user.email
        flash("Login successful.", "success")
        if user.role == "customer":
            return redirect(url_for("dashboard_customer"))
        elif user.role == "receptionist":
            return redirect(url_for("dashboard_receptionist"))
        else:
            return redirect(url_for("dashboard_admin"))
    return render_template("login.html", form=form)


@app.route("/logout")
def logout():
    session.pop("user_email", None)
    flash("Logged out.", "info")
    return redirect(url_for("index"))


# ============ PUBLIC / CUSTOMER ============

@app.route("/")
def index():
    rooms = Room.query.all()
    user = current_user()
    return render_template("index.html", rooms=rooms, user=user)


@app.route("/dashboard/customer")
@login_required(role_list=["customer"])
def dashboard_customer():
    user = current_user()
    reservations = Reservation.query.filter_by(user_id=user.id).order_by(Reservation.created_at.desc()).all()
    return render_template("dashboard_customer.html", user=user, reservations=reservations)


@app.route("/rooms")
@login_required(role_list=["customer"])
def rooms():
    rooms = Room.query.all()
    return render_template("rooms.html", rooms=rooms)


@app.route("/reserve", methods=["GET", "POST"])
@login_required(role_list=["customer"])
def reserve():
    user = current_user()
    form = ReservationForm()
    form.room_id.choices = [(r.id, f"{r.number} - {r.type}") for r in Room.query.all()]
    # hide user selection for customers
    form.user_id.choices = []

    if form.validate_on_submit():
        room = Room.query.get(form.room_id.data)
        nights = (form.check_out.data - form.check_in.data).days
        if nights <= 0:
            flash("Check-out must be after check-in.", "danger")
            return redirect(url_for("reserve"))

        # Check for conflicting reservations (exclude checked_out reservations)
        existing = Reservation.query.filter(
            Reservation.room_id == room.id,
            Reservation.status != "checked_out",
            Reservation.check_in < form.check_out.data,
            Reservation.check_out > form.check_in.data
        ).all()
        if existing:
            flash("Room not available for selected dates.", "danger")
            return redirect(url_for("reserve"))

        total_amount = room.price_per_night * nights
        res = Reservation(
            user_id=user.id,
            room_id=room.id,
            check_in=form.check_in.data,
            check_out=form.check_out.data,
            total_amount=total_amount,
            status="booked",
        )
        db.session.add(res)

        # create notification for receptionist
        note = Notification(
            message=f"New booking: {user.fullname} - Room {room.number} (Total: ₱{total_amount:.2f})",
            reserved_time=datetime.combine(form.check_in.data, datetime.min.time()),
            role_target="receptionist",
            notification_type="booking",
            user_id=user.id,
            reservation_id=res.id
        )
        db.session.add(note)

        db.session.commit()
        flash("Reservation created.", "success")
        return redirect(url_for("dashboard_customer"))

    # if POSTed but validation failed, surface errors for debugging
    if request.method == "POST" and form.errors:
        errors = []
        for f, errs in form.errors.items():
            errors.append(f"{f}: {', '.join(errs)}")
        flash("Form errors: " + "; ".join(errors), "danger")

    return render_template("booking_list.html", form=form)


@app.route("/feedback/<int:room_id>", methods=["GET", "POST"])
@login_required(role_list=["customer"])
def feedback(room_id):
    user = current_user()
    room = Room.query.get_or_404(room_id)
    form = FeedbackForm()
    if form.validate_on_submit():
        fb = Feedback(
            user_id=user.id,
            room_id=room.id,
            rating=form.rating.data,
            comment=form.comment.data
        )
        db.session.add(fb)
        db.session.commit()
        flash("Feedback submitted.", "success")
        return redirect(url_for("dashboard_customer"))
    return render_template("feedback.html", room=room, form=form)


# ============ RECEPTIONIST ============

@app.route("/dashboard/receptionist")
@login_required(role_list=["receptionist"])
def dashboard_receptionist():
    user = current_user()
    reservations = Reservation.query.order_by(Reservation.check_in.asc()).all()
    inventory = InventoryItem.query.all()
    notifications = Notification.query.filter_by(role_target="receptionist").order_by(Notification.reserved_time).all()
    now = datetime.utcnow()
    # rooms currently in cleaning (waiting to be marked available)
    rooms_cleaning = Room.query.filter_by(status="cleaning").all()
    return render_template(
        "dashboard_receptionist.html",
        user=user,
        reservations=reservations,
        inventory=inventory,
        notifications=notifications,
        now=now,
        rooms_cleaning=rooms_cleaning,
    )


@app.route("/receptionist/checkin/<int:res_id>")
@login_required(role_list=["receptionist"])
def receptionist_checkin(res_id):
    res = Reservation.query.get_or_404(res_id)
    # Only allow check-in when the reservation is still booked
    if res.status == "checked_out":
        flash("This reservation has already been checked out. Create a new reservation to check in again.", "danger")
        return redirect(url_for("dashboard_receptionist"))
    if res.status == "checked_in":
        flash("Guest already checked in.", "info")
        return redirect(url_for("dashboard_receptionist"))

    # proceed with check-in
    if res.status == "booked":
        res.status = "checked_in"
        res.room.status = "occupied"
        
        # Create check-in notification
        note = Notification(
            message=f"Check-in: {res.user.fullname} - Room {res.room.number} (Total: ₱{res.total_amount:.2f})",
            reserved_time=datetime.utcnow(),
            role_target="admin",
            notification_type="check_in",
            user_id=res.user_id,
            reservation_id=res.id
        )
        db.session.add(note)
        
        db.session.commit()
        flash("Guest checked in.", "success")
        return redirect(url_for("dashboard_receptionist"))

    # fallback for any other status
    flash("Reservation cannot be checked in.", "warning")
    return redirect(url_for("dashboard_receptionist"))


@app.route("/receptionist/checkout/<int:res_id>")
@login_required(role_list=["receptionist"])
def receptionist_checkout(res_id):
    res = Reservation.query.get_or_404(res_id)
    res.status = "checked_out"
    # mark room as cleaning/in-progress after checkout
    res.room.status = "cleaning"
    
    # Create check-out notification
    note = Notification(
        message=f"Check-out: {res.user.fullname} - Room {res.room.number} (Cleaning required)",
        reserved_time=datetime.utcnow(),
        role_target="receptionist",
        notification_type="check_out",
        user_id=res.user_id,
        reservation_id=res.id
    )
    db.session.add(note)
    
    db.session.commit()
    flash("Guest checked out.", "success")
    return redirect(url_for("dashboard_receptionist"))


@app.route("/receptionist/mark_available/<int:room_id>", methods=["POST"])
@login_required(role_list=["receptionist"])
def receptionist_mark_available(room_id):
    room = Room.query.get_or_404(room_id)
    room.status = "available"
    
    # Create done cleaning notification
    note = Notification(
        message=f"Done Cleaning: Room {room.number} is now available",
        reserved_time=datetime.utcnow(),
        role_target="admin",
        notification_type="done_cleaning"
    )
    db.session.add(note)
    
    db.session.commit()
    flash(f"Room {room.number} marked available.", "success")
    return redirect(url_for("dashboard_receptionist"))


@app.route("/inventory", methods=["GET", "POST"])
@login_required(role_list=["receptionist", "admin"])
def inventory():
    form = InventoryForm()
    rooms = Room.query.all()
    form.room_id.choices = [(0, "General hotel stock")] + [(r.id, f"Room {r.number}") for r in rooms]

    if form.validate_on_submit():
        room_id = form.room_id.data or None
        if room_id == 0:
            room_id = None
        
        # Check if item already exists with same name and room
        existing_item = InventoryItem.query.filter_by(
            name=form.name.data,
            room_id=room_id
        ).first()
        
        if existing_item:
            # Update existing item quantity
            existing_item.quantity += form.quantity.data
            flash("Inventory item updated.", "success")
        else:
            # Create new item
            item = InventoryItem(
                name=form.name.data,
                quantity=form.quantity.data,
                room_id=room_id,
            )
            db.session.add(item)
            flash("Inventory item saved.", "success")
        
        db.session.commit()
        return redirect(url_for("inventory"))

    items = InventoryItem.query.all()
    return render_template("inventory.html", form=form, items=items)


@app.route("/inventory/update/<int:item_id>", methods=["POST"])
@login_required(role_list=["receptionist", "admin"])
def inventory_update(item_id):
    item = InventoryItem.query.get_or_404(item_id)
    try:
        q = int(request.form.get('quantity', item.quantity))
    except Exception:
        flash("Invalid quantity.", "danger")
        return redirect(url_for("inventory"))
    item.quantity = q
    db.session.commit()
    flash("Inventory updated.", "success")
    return redirect(url_for("inventory"))


# ============ ADMIN ============

@app.route("/dashboard/admin")
@login_required(role_list=["admin"])
def dashboard_admin():
    today = datetime.utcnow().date()
    today_income = db.session.query(db.func.sum(Reservation.total_amount)).filter(
        db.func.date(Reservation.created_at) == today
    ).scalar() or 0

    reservations_count = Reservation.query.count()
    rooms_count = Room.query.count()
    feedback_count = Feedback.query.count()

    notifications = Notification.query.filter_by(role_target="admin").order_by(Notification.reserved_time).all()

    return render_template(
        "dashboard_admin.html",
        today_income=today_income,
        reservations_count=reservations_count,
        rooms_count=rooms_count,
        feedback_count=feedback_count,
        notifications=notifications,
    )


@app.route("/admin/rooms", methods=["GET", "POST"])
@login_required(role_list=["admin"])
def admin_rooms():
    form = RoomForm()
    if form.validate_on_submit():
        room = Room(
            number=form.number.data,
            type=form.type.data,
            description=form.description.data,
            price_per_night=form.price_per_night.data,
            status=form.status.data,
        )
        db.session.add(room)
        db.session.commit()
        flash("Room saved.", "success")
        return redirect(url_for("admin_rooms"))
    rooms = Room.query.all()
    return render_template("rooms.html", rooms=rooms, form=form, admin_mode=True)


@app.route("/admin/room/delete/<int:room_id>", methods=["POST"])
@login_required(role_list=["admin"])
def admin_delete_room(room_id):
    room = Room.query.get_or_404(room_id)
    
    # Check if room has any active reservations
    # Prevent deleting a room that has any reservations (including historical)
    existing_reservations = Reservation.query.filter(Reservation.room_id == room_id).count()
    if existing_reservations > 0:
        flash(f"Cannot delete room {room.number}. It has associated reservations.", "danger")
        return redirect(url_for("admin_rooms"))

    try:
        db.session.delete(room)
        db.session.commit()
        flash(f"Room {room.number} deleted successfully.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Failed to delete room {room.number}: {e}", "danger")

    return redirect(url_for("admin_rooms"))


@app.route("/admin/reservations")
@login_required(role_list=["admin"])
def admin_reservations():
    reservations = Reservation.query.order_by(Reservation.created_at.desc()).all()
    return render_template("booking_list.html", reservations=reservations, admin_view=True)


@app.route("/admin/reservation/edit/<int:res_id>", methods=["GET", "POST"])
@login_required(role_list=["admin", "receptionist"])
def admin_edit_reservation(res_id):
    res = Reservation.query.get_or_404(res_id)
    form = ReservationForm()
    form.room_id.choices = [(r.id, f"{r.number} - {r.type}") for r in Room.query.all()]

    if request.method == "GET":
        form.room_id.data = res.room_id
        form.check_in.data = res.check_in
        form.check_out.data = res.check_out

    if form.validate_on_submit():
        nights = (form.check_out.data - form.check_in.data).days
        if nights <= 0:
            flash("Check-out must be after check-in.", "danger")
            return redirect(url_for("admin_edit_reservation", res_id=res_id))

        # Check for conflicting reservations (excluding the current reservation and checked_out reservations)
        room = Room.query.get(form.room_id.data)
        existing = Reservation.query.filter(
            Reservation.id != res.id,
            Reservation.room_id == form.room_id.data,
            Reservation.status != "checked_out",
            Reservation.check_in < form.check_out.data,
            Reservation.check_out > form.check_in.data
        ).all()
        if existing:
            flash("This room has conflicting reservations for the selected dates.", "danger")
            return redirect(url_for("admin_edit_reservation", res_id=res_id))

        res.room_id = form.room_id.data
        res.check_in = form.check_in.data
        res.check_out = form.check_out.data
        res.total_amount = room.price_per_night * nights
        db.session.commit()
        flash("Reservation updated.", "success")
        return redirect(url_for("admin_reservations"))

    return render_template("booking_list.html", form=form, edit_mode=True)


@app.route("/reservation/add", methods=["GET", "POST"])
@login_required(role_list=["admin", "receptionist"])
def reservation_add():
    form = ReservationForm()
    form.room_id.choices = [(r.id, f"{r.number} - {r.type}") for r in Room.query.all()]
    # populate customers for selection
    form.user_id.choices = [(u.id, u.fullname) for u in User.query.filter_by(role="customer").all()]

    if form.validate_on_submit():
        room = Room.query.get(form.room_id.data)
        nights = (form.check_out.data - form.check_in.data).days
        if nights <= 0:
            flash("Check-out must be after check-in.", "danger")
            return redirect(url_for("reservation_add"))

        existing = Reservation.query.filter(
            Reservation.room_id == room.id,
            Reservation.status != "checked_out",
            Reservation.check_in < form.check_out.data,
            Reservation.check_out > form.check_in.data
        ).all()
        if existing:
            flash("Room not available for selected dates.", "danger")
            return redirect(url_for("reservation_add"))

        total_amount = room.price_per_night * nights
        res = Reservation(
            user_id=form.user_id.data,
            room_id=room.id,
            check_in=form.check_in.data,
            check_out=form.check_out.data,
            total_amount=total_amount,
            status="booked",
        )
        db.session.add(res)
        note = Notification(
            message=f"New booking: {User.query.get(form.user_id.data).fullname} - Room {room.number} (Total: ₱{total_amount:.2f})",
            reserved_time=datetime.combine(form.check_in.data, datetime.min.time()),
            role_target="receptionist",
            notification_type="booking",
            user_id=form.user_id.data,
            reservation_id=res.id
        )
        db.session.add(note)
        db.session.commit()
        flash("Reservation created.", "success")
        return redirect(url_for("dashboard_receptionist"))

    # if POSTed but validation failed, show errors to help debugging
    if request.method == "POST" and form.errors:
        errors = []
        for f, errs in form.errors.items():
            errors.append(f"{f}: {', '.join(errs)}")
        flash("Form errors: " + "; ".join(errors), "danger")

    return render_template("booking_list.html", form=form)


@app.route("/reservation/delete/<int:res_id>")
@login_required(role_list=["admin", "receptionist"])
def reservation_delete(res_id):
    res = Reservation.query.get_or_404(res_id)
    db.session.delete(res)
    db.session.commit()
    flash("Reservation deleted.", "success")
    # redirect back to appropriate dashboard
    user = current_user()
    if user and user.role == "admin":
        return redirect(url_for("admin_reservations"))
    return redirect(url_for("dashboard_receptionist"))


@app.route("/admin/feedback")
@login_required(role_list=["admin"])
def admin_feedback():
    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).all()
    return render_template("admin_feedback.html", feedbacks=feedbacks)


@app.route("/admin/income")
@login_required(role_list=["admin"])
def admin_income():
    today = datetime.utcnow().date()
    today_income = db.session.query(db.func.sum(Reservation.total_amount)).filter(
        db.func.date(Reservation.created_at) == today
    ).scalar() or 0
    reservations = Reservation.query.order_by(Reservation.created_at.desc()).all()
    return render_template("admin_income.html", today_income=today_income, reservations=reservations)


# ============ NOTIFICATIONS VIEW (shared) ============

@app.route("/notifications")
@login_required(role_list=["receptionist", "admin"])
def notifications_view():
    user = current_user()
    notifications = Notification.query.filter_by(role_target=user.role).order_by(Notification.reserved_time).all()
    now = datetime.utcnow()
    return render_template("notifications.html", notifications=notifications, now=now)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        # seed one admin and some rooms if empty
        if not User.query.filter_by(role="admin").first():
            admin = User(
                fullname="Main Admin",
                email="admin@hotel.com",
                password=generate_password_hash("admin123"),
                role="admin",
            )
            db.session.add(admin)

        # ensure a baseline set of rooms exist (don't duplicate by room number)
        rooms_to_ensure = [
            ("101", "Single", "Single bed room", 700.0),
            ("102", "Double", "Double bed room", 1500.0),
            ("201", "Suite", "Suite with sea view", 2000.0),
            ("103", "Single", "Single bed room", 700.0),
            ("104", "Single", "Cozy single room", 700.0),
            ("105", "Double", "Double bed room", 1500.0),
            ("106", "Suite", "Corner suite with view", 2000.0),
            ("202", "Double", "Double with balcony", 1500.0),
            ("203", "Single", "Economy single", 700.0),
            ("204", "Suite", "Executive suite", 2000.0),
        ]
        for number, typ, desc, price in rooms_to_ensure:
            if not Room.query.filter_by(number=number).first():
                db.session.add(Room(number=number, type=typ, description=desc, price_per_night=price))

        db.session.commit()

        # seed inventory items with fixed list if none exist
        if InventoryItem.query.count() == 0:
            seed_items = {
                "towels": 50,
                "bedsheets": 40,
                "soap": 100,
                "shampoo": 100,
                "toilet_paper": 120,
                "keycards": 30,
            }
            for name, qty in seed_items.items():
                db.session.add(InventoryItem(name=name, quantity=qty))
            db.session.commit()

    app.run(debug=True)
