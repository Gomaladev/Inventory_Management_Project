from flask import Flask, render_template
from .database import init_db

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "secret123"
    app.config["DATABASE"] = "instance/inventory.db"

    init_db(app)

    from app.routes.products import products_bp
    from app.routes.locations import locations_bp
    from app.routes.movements import movements_bp

    app.register_blueprint(products_bp)
    app.register_blueprint(locations_bp)
    app.register_blueprint(movements_bp)

    @app.route("/")
    def index():
        return render_template('index.html')

    return app