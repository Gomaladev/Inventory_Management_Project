from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from forms import ProductForm, LocationForm, MovementForm
from models import db, Product, Location, ProductMovement, init_app

app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-this-secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

init_app(app)

@app.route('/')
def index():
    return redirect(url_for('report'))

# PRODUCTS
@app.route('/products')
def products():
    items = Product.query.all()
    return render_template('products.html', products=items)

@app.route('/product/add', methods=['GET','POST'])
def product_add():
    form = ProductForm()
    if form.validate_on_submit():
        p = Product(product_id=form.product_id.data.strip(), name=form.name.data.strip())
        db.session.add(p)
        db.session.commit()
        flash('Product added', 'success')
        return redirect(url_for('products'))
    return render_template('product_form.html', form=form, action='Add')

@app.route('/product/edit/<string:pid>', methods=['GET','POST'])
def product_edit(pid):
    p = Product.query.filter_by(product_id=pid).first_or_404()
    form = ProductForm(obj=p)
    if form.validate_on_submit():
        p.product_id = form.product_id.data.strip()
        p.name = form.name.data.strip()
        db.session.commit()
        flash('Product updated', 'success')
        return redirect(url_for('products'))
    return render_template('product_form.html', form=form, action='Edit')

@app.route('/product/view/<string:pid>')
def product_view(pid):
    p = Product.query.filter_by(product_id=pid).first_or_404()
    return render_template('product_form.html', form=ProductForm(obj=p), action='View', readonly=True)

# LOCATIONS
@app.route('/locations')
def locations():
    items = Location.query.all()
    return render_template('locations.html', locations=items)

@app.route('/location/add', methods=['GET','POST'])
def location_add():
    form = LocationForm()
    if form.validate_on_submit():
        l = Location(location_id=form.location_id.data.strip(), name=form.name.data.strip())
        db.session.add(l)
        db.session.commit()
        flash('Location added', 'success')
        return redirect(url_for('locations'))
    return render_template('location_form.html', form=form, action='Add')

@app.route('/location/edit/<string:lid>', methods=['GET','POST'])
def location_edit(lid):
    l = Location.query.filter_by(location_id=lid).first_or_404()
    form = LocationForm(obj=l)
    if form.validate_on_submit():
        l.location_id = form.location_id.data.strip()
        l.name = form.name.data.strip()
        db.session.commit()
        flash('Location updated', 'success')
        return redirect(url_for('locations'))
    return render_template('location_form.html', form=form, action='Edit')

@app.route('/location/view/<string:lid>')
def location_view(lid):
    l = Location.query.filter_by(location_id=lid).first_or_404()
    return render_template('location_form.html', form=LocationForm(obj=l), action='View', readonly=True)

# MOVEMENTS
@app.route('/movements')
def movements():
    items = ProductMovement.query.order_by(ProductMovement.timestamp.desc()).all()
    return render_template('movements.html', movements=items)

@app.route('/movement/add', methods=['GET','POST'])
def movement_add():
    form = MovementForm()
    form.populate_choices()
    if form.validate_on_submit():
        mv = ProductMovement(
            movement_id=form.movement_id.data.strip(),
            timestamp=form.timestamp.data or datetime.utcnow(),
            from_location=form.from_location.data or None,
            to_location=form.to_location.data or None,
            product_id=form.product_id.data,
            qty=form.qty.data
        )
        db.session.add(mv)
        db.session.commit()
        flash('Movement recorded', 'success')
        return redirect(url_for('movements'))
    return render_template('movement_form.html', form=form, action='Add')

@app.route('/movement/edit/<string:mid>', methods=['GET','POST'])
def movement_edit(mid):
    mv = ProductMovement.query.filter_by(movement_id=mid).first_or_404()
    form = MovementForm(obj=mv)
    form.populate_choices()
    if form.validate_on_submit():
        mv.movement_id = form.movement_id.data.strip()
        mv.timestamp = form.timestamp.data or mv.timestamp
        mv.from_location = form.from_location.data or None
        mv.to_location = form.to_location.data or None
        mv.product_id = form.product_id.data
        mv.qty = form.qty.data
        db.session.commit()
        flash('Movement updated', 'success')
        return redirect(url_for('movements'))
    return render_template('movement_form.html', form=form, action='Edit')

@app.route('/movement/view/<string:mid>')
def movement_view(mid):
    mv = ProductMovement.query.filter_by(movement_id=mid).first_or_404()
    form = MovementForm(obj=mv)
    form.populate_choices()
    return render_template('movement_form.html', form=form, action='View', readonly=True)

# REPORT: balance per product per location
@app.route('/report')
def report():
    # Get all products and locations
    products = Product.query.all()
    locations = Location.query.all()

    # Build balances dict: (product_id, location_id) -> qty
    balances = {}
    # initialize zeros
    for p in products:
        for l in locations:
            balances[(p.product_id, l.location_id)] = 0

    movements = ProductMovement.query.order_by(ProductMovement.timestamp).all()
    for m in movements:
        pid = m.product_id
        qty = m.qty or 0
        # moving into a location -> increase that location
        if m.to_location:
            key = (pid, m.to_location)
            balances[key] = balances.get(key, 0) + qty
        # moving out of a location -> decrease that location
        if m.from_location:
            key = (pid, m.from_location)
            balances[key] = balances.get(key, 0) - qty

    # Build rows for display: list of dicts with product, location, qty
    rows = []
    for (pid, lid), qty in balances.items():
        if qty != 0:
            p = Product.query.filter_by(product_id=pid).first()
            l = Location.query.filter_by(location_id=lid).first()
            rows.append({
                'product_id': pid,
                'product_name': p.name if p else pid,
                'location_id': lid,
                'location_name': l.name if l else lid,
                'qty': qty
            })
    # also include zero balances optionally; for demo include zeros for clarity
    # (if you want only nonzero balances, filter above)
    # sort rows
    rows = sorted(rows, key=lambda r: (r['product_name'], r['location_name']))
    return render_template('report.html', rows=rows, products=products, locations=locations)

if __name__ == '__main__':
    app.run(debug=True)
