from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

def init_app(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()

class Product(db.Model):
    __tablename__ = 'product'
    product_id = db.Column(db.String(64), primary_key=True)
    name = db.Column(db.String(200), nullable=False)

    def __repr__(self):
        return f"<Product {self.product_id} - {self.name}>"

class Location(db.Model):
    __tablename__ = 'location'
    location_id = db.Column(db.String(64), primary_key=True)
    name = db.Column(db.String(200), nullable=False)

    def __repr__(self):
        return f"<Location {self.location_id} - {self.name}>"

class ProductMovement(db.Model):
    __tablename__ = 'product_movement'
    movement_id = db.Column(db.String(64), primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    from_location = db.Column(db.String(64), db.ForeignKey('location.location_id'), nullable=True)
    to_location = db.Column(db.String(64), db.ForeignKey('location.location_id'), nullable=True)
    product_id = db.Column(db.String(64), db.ForeignKey('product.product_id'), nullable=False)
    qty = db.Column(db.Integer, default=0, nullable=False)

    def __repr__(self):
        return f"<Movement {self.movement_id} {self.product_id} {self.qty} from {self.from_location} to {self.to_location}>"
