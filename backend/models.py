from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db

class TimestampMixin:
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

class Showroom(TimestampMixin, db.Model):
    __tablename__ = 'showrooms'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    slug = db.Column(db.String(180), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(40))
    email = db.Column(db.String(160))
    is_active = db.Column(db.Boolean, default=True, nullable=False)

class User(TimestampMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    showroom_id = db.Column(db.Integer, db.ForeignKey('showrooms.id'), nullable=False, index=True)
    name = db.Column(db.String(140), nullable=False)
    email = db.Column(db.String(160), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False, default='staff')
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    def set_password(self, password): self.password_hash = generate_password_hash(password)
    def check_password(self, password): return check_password_hash(self.password_hash, password)

class Vehicle(TimestampMixin, db.Model):
    __tablename__ = 'vehicles'
    id = db.Column(db.Integer, primary_key=True)
    showroom_id = db.Column(db.Integer, db.ForeignKey('showrooms.id'), nullable=False, index=True)
    stock_number = db.Column(db.String(50), nullable=False)
    make = db.Column(db.String(80), nullable=False)
    model = db.Column(db.String(100), nullable=False)
    year = db.Column(db.Integer)
    vehicle_condition = db.Column(db.String(10), nullable=False, default='used')
    variant = db.Column(db.String(100))
    registration_number = db.Column(db.String(40))
    color = db.Column(db.String(50))
    mileage_km = db.Column(db.Integer)
    purchase_price = db.Column(db.Numeric(14,2), default=0, nullable=False)
    asking_price = db.Column(db.Numeric(14,2), default=0, nullable=False)
    status = db.Column(db.String(20), default='available', nullable=False)
    notes = db.Column(db.Text)
    __table_args__ = (db.UniqueConstraint('showroom_id','stock_number', name='uq_vehicle_stock_per_showroom'),)

class Contact(TimestampMixin, db.Model):
    __tablename__ = 'contacts'
    id = db.Column(db.Integer, primary_key=True)
    showroom_id = db.Column(db.Integer, db.ForeignKey('showrooms.id'), nullable=False, index=True)
    contact_type = db.Column(db.String(20), nullable=False) # customer or supplier
    name = db.Column(db.String(160), nullable=False)
    phone = db.Column(db.String(40))
    email = db.Column(db.String(160))
    address = db.Column(db.Text)
    notes = db.Column(db.Text)

class Expense(TimestampMixin, db.Model):
    __tablename__ = 'expenses'
    id = db.Column(db.Integer, primary_key=True)
    showroom_id = db.Column(db.Integer, db.ForeignKey('showrooms.id'), nullable=False, index=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'), nullable=True, index=True)
    title = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    paid_to = db.Column(db.String(160))
    amount = db.Column(db.Numeric(14,2), nullable=False)
    expense_date = db.Column(db.Date, nullable=False)
    notes = db.Column(db.Text)


class Purchase(TimestampMixin, db.Model):
    __tablename__ = 'purchases'
    id = db.Column(db.Integer, primary_key=True)
    showroom_id = db.Column(db.Integer, db.ForeignKey('showrooms.id'), nullable=False, index=True)
    vehicle_description = db.Column(db.String(220), nullable=False)
    supplier_name = db.Column(db.String(160))
    amount = db.Column(db.Numeric(14,2), nullable=False)
    purchase_date = db.Column(db.Date, nullable=False)
    payment_status = db.Column(db.String(20), nullable=False, default='paid')
    notes = db.Column(db.Text)

class Sale(TimestampMixin, db.Model):
    __tablename__ = 'sales'
    id = db.Column(db.Integer, primary_key=True)
    showroom_id = db.Column(db.Integer, db.ForeignKey('showrooms.id'), nullable=False, index=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'), nullable=True)
    vehicle_description = db.Column(db.String(220), nullable=False)
    customer_name = db.Column(db.String(160), nullable=False)
    amount = db.Column(db.Numeric(14,2), nullable=False)
    sale_date = db.Column(db.Date, nullable=False)
    payment_status = db.Column(db.String(20), nullable=False, default='paid')
    notes = db.Column(db.Text)

class DiaryEntry(TimestampMixin, db.Model):
    __tablename__ = 'diary_entries'
    id = db.Column(db.Integer, primary_key=True)
    showroom_id = db.Column(db.Integer, db.ForeignKey('showrooms.id'), nullable=False, index=True)
    entry_date = db.Column(db.Date, nullable=False)
    title = db.Column(db.String(180), nullable=False)
    details = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(60), default='General')

class AccountEntry(TimestampMixin, db.Model):
    __tablename__ = 'account_entries'
    id = db.Column(db.Integer, primary_key=True)
    showroom_id = db.Column(db.Integer, db.ForeignKey('showrooms.id'), nullable=False, index=True)
    entry_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.String(200), nullable=False)
    entry_type = db.Column(db.String(10), nullable=False)  # debit or credit
    amount = db.Column(db.Numeric(14,2), nullable=False)
    reference = db.Column(db.String(80))
