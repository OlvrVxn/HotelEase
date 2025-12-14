from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, IntegerField, SelectField, DateField, FloatField
from wtforms.validators import DataRequired, Length, EqualTo, NumberRange


class RegisterForm(FlaskForm):
    fullname = StringField("Full name", validators=[DataRequired(), Length(min=3, max=120)])
    email = StringField("Email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("Confirm password", validators=[DataRequired(), EqualTo("password")])
    role = SelectField("Role", choices=[("customer", "Customer"), ("receptionist", "Receptionist")])
    submit = SubmitField("Create account")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign in")


class ReservationForm(FlaskForm):
    room_id = SelectField("Room", coerce=int)
    # do not validate choice membership here because customers don't render the select
    # (we set user server-side for customer reservations)
    user_id = SelectField("Customer", coerce=int, choices=[], validate_choice=False)  # populated for admin/receptionist
    check_in = DateField("Check-in date", validators=[DataRequired()])
    check_out = DateField("Check-out date", validators=[DataRequired()])
    submit = SubmitField("Reserve")


class FeedbackForm(FlaskForm):
    rating = IntegerField("Rating (1–5)", validators=[DataRequired(), NumberRange(min=1, max=5)])
    comment = TextAreaField("Comment", validators=[DataRequired(), Length(min=5)])
    submit = SubmitField("Submit feedback")


class InventoryForm(FlaskForm):
    name = StringField("Item name", validators=[DataRequired()])
    quantity = IntegerField("Quantity", validators=[DataRequired()])
    room_id = SelectField("Room (optional)", coerce=int, choices=[])
    submit = SubmitField("Save")


class RoomForm(FlaskForm):
    number = StringField("Room number", validators=[DataRequired()])
    type = StringField("Room type", validators=[DataRequired()])
    description = TextAreaField("Description", validators=[DataRequired()])
    price_per_night = FloatField("Price per night", validators=[DataRequired()])
    status = SelectField("Status", choices=[("available", "Available"), ("occupied", "Occupied")])
    submit = SubmitField("Save")
