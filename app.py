from flask import Flask
from routes.product_routes import product_bp
from routes.reservation_routes import reservation_bp

app = Flask(__name__)

# register route files
app.register_blueprint(product_bp)
app.register_blueprint(reservation_bp)

if __name__ == "__main__":
    app.run(debug=True)
