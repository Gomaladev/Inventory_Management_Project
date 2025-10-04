from app import app
from models import db, Product, Location, ProductMovement
from datetime import datetime, timedelta
import random

def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # Create 4 products
        products = [
            Product(product_id='P-A', name='Product A'),
            Product(product_id='P-B', name='Product B'),
            Product(product_id='P-C', name='Product C'),
            Product(product_id='P-D', name='Product D'),
        ]
        for p in products:
            db.session.add(p)

        # Create 4 locations
        locations = [
            Location(location_id='L-X', name='Warehouse X'),
            Location(location_id='L-Y', name='Warehouse Y'),
            Location(location_id='L-Z', name='Warehouse Z'),
            Location(location_id='L-Store', name='Store Front'),
        ]
        for l in locations:
            db.session.add(l)

        db.session.commit()

        # Create ~20 movements
        movements = []
        base_time = datetime.utcnow() - timedelta(days=10)
        for i in range(1, 21):
            mv_id = f"M-{i:03d}"
            # random product
            prod = random.choice(products).product_id
            # random movement type: incoming (from None), outgoing (to None), transfer (both)
            typ = random.choice(['in','out','transfer'])
            qty = random.randint(1,50)
            ts = base_time + timedelta(hours=i*6)

            if typ == 'in':
                # incoming to random location
                to = random.choice(locations).location_id
                m = ProductMovement(movement_id=mv_id, timestamp=ts, from_location=None, to_location=to, product_id=prod, qty=qty)
            elif typ == 'out':
                # outgoing from random location
                frm = random.choice(locations).location_id
                m = ProductMovement(movement_id=mv_id, timestamp=ts, from_location=frm, to_location=None, product_id=prod, qty=qty)
            else:
                # transfer from one location to another (different)
                a, b = random.sample(locations, 2)
                m = ProductMovement(movement_id=mv_id, timestamp=ts, from_location=a.location_id, to_location=b.location_id, product_id=prod, qty=qty)
            movements.append(m)
            db.session.add(m)

        db.session.commit()
        print("Seeded database with sample products, locations and movements.")

if __name__ == '__main__':
    seed()
