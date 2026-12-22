from datetime import timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from sqlalchemy import or_
from .extensions import db
from .models import User, Showroom, Vehicle, Contact, Expense

api = Blueprint('api', __name__)

def error(message, code=400): return jsonify({'error': message}), code

def current_user():
    uid = get_jwt_identity()
    return db.session.get(User, int(uid)) if uid else None

def scoped_query(model):
    user = current_user()
    return model.query.filter_by(showroom_id=user.showroom_id)

@api.post('/auth/register')
def register():
    data = request.get_json(silent=True) or {}
    required = ['showroom_name','name','email','password']
    if any(not data.get(k) for k in required): return error('Showroom, name, email and password are required.')
    if len(data['password']) < 10: return error('Password must be at least 10 characters.')
    email = data['email'].strip().lower()
    if User.query.filter_by(email=email).first(): return error('Email is already registered.', 409)
    import re
    slug = re.sub(r'[^a-z0-9]+','-',data['showroom_name'].lower()).strip('-')
    base, n = slug or 'showroom', 1
    while Showroom.query.filter_by(slug=slug).first(): n += 1; slug = f'{base}-{n}'
    showroom = Showroom(name=data['showroom_name'].strip(), slug=slug)
    db.session.add(showroom); db.session.flush()
    user = User(showroom_id=showroom.id, name=data['name'].strip(), email=email, role='owner')
    user.set_password(data['password']); db.session.add(user); db.session.commit()
    token = create_access_token(identity=str(user.id), expires_delta=timedelta(hours=12))
    return jsonify({'access_token': token, 'user': {'id':user.id,'name':user.name,'email':user.email,'role':user.role,'showroom_id':showroom.id}}), 201

@api.post('/auth/login')
def login():
    data = request.get_json(silent=True) or {}
    user = User.query.filter_by(email=(data.get('email') or '').strip().lower(), is_active=True).first()
    if not user or not user.check_password(data.get('password') or ''): return error('Invalid email or password.', 401)
    token = create_access_token(identity=str(user.id), expires_delta=timedelta(hours=12))
    return jsonify({'access_token':token,'user':{'id':user.id,'name':user.name,'email':user.email,'role':user.role,'showroom_id':user.showroom_id}})

@api.get('/auth/me')
@jwt_required()
def me():
    u=current_user(); return jsonify({'id':u.id,'name':u.name,'email':u.email,'role':u.role,'showroom_id':u.showroom_id})

@api.get('/vehicles')
@jwt_required()
def list_vehicles():
    q=(request.args.get('q') or '').strip()
    query=scoped_query(Vehicle)
    if q: query=query.filter(or_(Vehicle.make.ilike(f'%{q}%'),Vehicle.model.ilike(f'%{q}%'),Vehicle.stock_number.ilike(f'%{q}%'),Vehicle.registration_number.ilike(f'%{q}%')))
    rows=query.order_by(Vehicle.created_at.desc()).limit(500).all()
    return jsonify([vehicle_json(v) for v in rows])

def vehicle_json(v):
    return {'id':v.id,'stock_number':v.stock_number,'make':v.make,'model':v.model,'year':v.year,'variant':v.variant,'registration_number':v.registration_number,'color':v.color,'mileage_km':v.mileage_km,'purchase_price':float(v.purchase_price or 0),'asking_price':float(v.asking_price or 0),'status':v.status,'notes':v.notes}

@api.post('/vehicles')
@jwt_required()
def create_vehicle():
    d=request.get_json(silent=True) or {}
    if not d.get('stock_number') or not d.get('make') or not d.get('model'): return error('Stock number, make and model are required.')
    v=Vehicle(showroom_id=current_user().showroom_id, **{k:d.get(k) for k in ['stock_number','make','model','year','variant','registration_number','color','mileage_km','purchase_price','asking_price','status','notes'] if k in d})
    db.session.add(v)
    try: db.session.commit()
    except Exception: db.session.rollback(); return error('Could not save vehicle. Check duplicate stock number and field values.',409)
    return jsonify(vehicle_json(v)),201

@api.put('/vehicles/<int:vehicle_id>')
@jwt_required()
def update_vehicle(vehicle_id):
    v=scoped_query(Vehicle).filter_by(id=vehicle_id).first_or_404(); d=request.get_json(silent=True) or {}
    for k in ['stock_number','make','model','year','variant','registration_number','color','mileage_km','purchase_price','asking_price','status','notes']:
        if k in d: setattr(v,k,d[k])
    db.session.commit(); return jsonify(vehicle_json(v))

@api.delete('/vehicles/<int:vehicle_id>')
@jwt_required()
def delete_vehicle(vehicle_id):
    v=scoped_query(Vehicle).filter_by(id=vehicle_id).first_or_404(); db.session.delete(v); db.session.commit(); return '',204

@api.get('/contacts')
@jwt_required()
def list_contacts():
    rows=scoped_query(Contact).order_by(Contact.created_at.desc()).limit(500).all()
    return jsonify([{'id':x.id,'contact_type':x.contact_type,'name':x.name,'phone':x.phone,'email':x.email,'address':x.address,'notes':x.notes} for x in rows])

@api.post('/contacts')
@jwt_required()
def create_contact():
    d=request.get_json(silent=True) or {}
    if not d.get('name') or d.get('contact_type') not in ['customer','supplier']: return error('Name and valid contact_type are required.')
    x=Contact(showroom_id=current_user().showroom_id, **{k:d.get(k) for k in ['contact_type','name','phone','email','address','notes'] if k in d})
    db.session.add(x); db.session.commit(); return jsonify({'id':x.id,'name':x.name,'contact_type':x.contact_type}),201

@api.get('/expenses')
@jwt_required()
def list_expenses():
    rows=scoped_query(Expense).order_by(Expense.expense_date.desc()).limit(500).all()
    return jsonify([{'id':x.id,'title':x.title,'category':x.category,'amount':float(x.amount),'expense_date':x.expense_date.isoformat(),'notes':x.notes} for x in rows])

@api.post('/expenses')
@jwt_required()
def create_expense():
    from datetime import date
    d=request.get_json(silent=True) or {}
    try: amount=float(d.get('amount',0)); day=date.fromisoformat(d.get('expense_date'))
    except (TypeError,ValueError): return error('Valid amount and expense_date (YYYY-MM-DD) are required.')
    if amount<=0 or not d.get('title') or not d.get('category'): return error('Title, category and positive amount are required.')
    x=Expense(showroom_id=current_user().showroom_id,title=d['title'],category=d['category'],amount=amount,expense_date=day,notes=d.get('notes'))
    db.session.add(x); db.session.commit(); return jsonify({'id':x.id}),201

@api.get('/dashboard')
@jwt_required()
def dashboard():
    q=scoped_query(Vehicle)
    return jsonify({'total_vehicles':q.count(),'available_vehicles':q.filter_by(status='available').count(),'sold_vehicles':q.filter_by(status='sold').count(),'total_inventory_value':float(db.session.query(db.func.coalesce(db.func.sum(Vehicle.asking_price),0)).filter_by(showroom_id=current_user().showroom_id).scalar() or 0),'customers':scoped_query(Contact).filter_by(contact_type='customer').count(),'suppliers':scoped_query(Contact).filter_by(contact_type='supplier').count(),'expenses_total':float(db.session.query(db.func.coalesce(db.func.sum(Expense.amount),0)).filter_by(showroom_id=current_user().showroom_id).scalar() or 0)})
