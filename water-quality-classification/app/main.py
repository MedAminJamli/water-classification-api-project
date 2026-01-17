"""
Main Flask application for Water Quality Classification API.
"""

from flask import Flask, jsonify
from flask_cors import CORS
from flasgger import Swagger
import logging
import os
import sys

# Add the project root to sys.path to resolve 'app' module imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# CRITICAL Environment Check
try:
    import jwt
    if not hasattr(jwt, 'encode'):
        print("\n" + "!"*60)
        print("CRITICAL ERROR: 'jwt' package installed instead of 'PyJWT'!")
        print("Please run: pip uninstall -y jwt PyJWT && pip install PyJWT")
        print("!"*60 + "\n")
    else:
        print("✅ Environment: PyJWT (jwt.encode) is successfully loaded.")
except ImportError:
    print("❌ Environment: PyJWT is NOT installed.")

# Import blueprints
from app.routes.auth import bp as auth_bp
from app.routes.predict import bp as predict_bp
from app.routes.water_brands import bp as water_brands_bp
from app.models.water_brand import get_water_brand_store

# Initialize store early to trigger seeding
store = get_water_brand_store()
print(f"✅ Data Store: {len(store.get_all_brands())} water brands loaded.")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# Enable CORS  
CORS(app)

# Swagger configuration
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec',
            "route": '/apispec.json',
            "rule_filter": lambda rule: True,  # all in
            "model_filter": lambda tag: True,  # all in
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/api-docs"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Water Quality Classification API",
        "description": "API for water quality classification using rule-based logic and brand management. Includes JWT authentication.",
        "version": "1.0.0",
        "contact": {
            "name": "API Support"
        }
    },
    "basePath": "/",
    "schemes": ["http", "https"],
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "JWT Authorization header using the Bearer scheme. Example: \"Authorization: Bearer {token}\""
        }
    }
}

# Initialize Swagger
swagger = Swagger(app, config=swagger_config, template=swagger_template)

# Register Blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(predict_bp, url_prefix='/api/v1')
app.register_blueprint(water_brands_bp, url_prefix='/api/v1')

@app.route("/")
def root():
    """
    Root endpoint
    ---
    tags:
      - General
    responses:
      200:
        description: API information
        schema:
          type: object
          properties:
            message:
              type: string
            version:
              type: string
            swagger_ui:
              type: string
            auth_endpoints:
              type: string
            api_v1_endpoints:
              type: string
    """
    return jsonify({
        "message": "Water Quality Classification API",
        "version": "1.0.0",
        "swagger_ui": "/api-docs",
        "auth_endpoints": "/api/auth",
        "api_v1_endpoints": "/api/v1"
    })

@app.route("/api/v1/health")
def health():
    """
    Health check endpoint
    ---
    tags:
      - General
    responses:
      200:
        description: Service health status
        schema:
          type: object
          properties:
            status:
              type: string
            service:
              type: string
    """
    return jsonify({
        "status": "healthy",
        "service": "water-quality-api"
    })

if __name__ == "__main__":
    logger.info("Starting Water Quality Classification API...")
    logger.info("Swagger UI: http://localhost:8080/api-docs")
    # Using 8080 as verified in previous steps
    app.run(host="0.0.0.0", port=8080, debug=True)
