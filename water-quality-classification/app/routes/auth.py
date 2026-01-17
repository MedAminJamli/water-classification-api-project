"""
Authentication routes for login and token management.
"""

from flask import Blueprint, request, jsonify
from flasgger import swag_from
from app.models.user import get_user_store
from marshmallow import ValidationError
import logging

logger = logging.getLogger(__name__)

# Create Flask Blueprint
bp = Blueprint('auth', __name__)


@bp.route("/login", methods=["POST"])
@swag_from({
    'tags': ['Authentication'],
    'summary': 'User Login / Get Access Token',
    'description': 'Authenticates a user and returns a JWT access token. \n- **Expert**: Use username `expert` and password `expert123` \n- **Client**: Use username `client` (passwordless, leave password empty)',
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'required': ['username'],
                'properties': {
                    'username': {'type': 'string', 'example': 'expert'},
                    'password': {'type': 'string', 'example': 'expert123'}
                }
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Login successful',
            'schema': {
                'type': 'object',
                'properties': {
                    'token': {'type': 'string', 'description': 'JWT access token'},
                    'user': {
                        'type': 'object',
                        'properties': {
                            'username': {'type': 'string'},
                            'role': {'type': 'string'},
                            'user_id': {'type': 'string'}
                        }
                    }
                }
            }
        },
        401: {
            'description': 'Invalid credentials'
        }
    }
})
def login():
    """
    User login endpoint.
    
    Request Body:
        {
            "username": "expert",
            "password": "expert123"
        }
    
    Returns:
        JWT token and user information
    """
    try:
        json_data = request.get_json()
        
        if not json_data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        username = json_data.get('username')
        password = json_data.get('password')
        
        # Expert requires password, client does not
        if not username or (username != 'client' and not password):
            return jsonify({"error": "Username and password are required"}), 400
        
        # Get user from store
        user_store = get_user_store()
        user = user_store.get_user_by_username(username)
        
        if not user or not user.check_password(password):
            return jsonify({"error": "Invalid username or password"}), 401
        
        # Generate token
        token = user.generate_token()
        
        return jsonify({
            "token": token,
            "user": {
                "username": user.username,
                "role": user.role,
                "user_id": user.user_id
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({"error": f"Login failed: {str(e)}"}), 500
