
"""
Authentication and authorization middleware.
"""

from functools import wraps
from flask import request, jsonify
from app.models.user import verify_token, get_user_store
from typing import Callable, Optional


def require_auth(f: Callable) -> Callable:
    """
    Decorator to require authentication.
    
    Usage:
        @require_auth
        def my_endpoint():
            ...
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        
        # Get token from Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                # Format: "Bearer <token>"
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({'error': 'Invalid authorization header format. Use: Bearer <token>'}), 401
        
        if not token:
            return jsonify({'error': 'Authentication required. Provide token in Authorization header.'}), 401
        
        # Verify token
        payload = verify_token(token)
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Add user info to request context
        request.current_user = payload
        return f(*args, **kwargs)
    
    return decorated_function


def require_role(allowed_roles: list) -> Callable:
    """
    Decorator to require specific role(s).
    
    Usage:
        @require_role(['expert'])
        def expert_only_endpoint():
            ...
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        @require_auth
        def decorated_function(*args, **kwargs):
            user_role = request.current_user.get('role')
            
            if user_role not in allowed_roles:
                return jsonify({
                    'error': f'Access denied. Required role: {", ".join(allowed_roles)}'
                }), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator


def require_expert(f: Callable) -> Callable:
    """
    Decorator to require expert role.
    
    Usage:
        @require_expert
        def expert_endpoint():
            ...
    """
    return require_role(['expert'])(f)


def optional_auth(f: Callable) -> Callable:
    """
    Decorator for optional authentication (doesn't fail if no token).
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        request.current_user = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header and auth_header.startswith('Bearer '):
                try:
                    token = auth_header.split(' ')[1]
                    payload = verify_token(token)
                    if payload:
                        request.current_user = payload
                except (IndexError, Exception):
                    pass
        
        return f(*args, **kwargs)
    
    return decorated_function
