"""
User models for authentication and authorization.
"""

from typing import Dict, Optional
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
import os

# Secret key for JWT (in production, use environment variable)
SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production-2024')


class User:
    """User model for authentication."""
    
    def __init__(self, username: str, password: str, role: str, user_id: Optional[str] = None):
        """
        Initialize a user.
        
        Args:
            username: Username for login
            password: Plain text password (will be hashed)
            role: User role ('expert' or 'client')
            user_id: Optional user ID
        """
        self.user_id = user_id or username
        self.username = username
        self.password_hash = generate_password_hash(password)
        self.role = role
        self.created_at = datetime.datetime.utcnow()
    
    def check_password(self, password: str) -> bool:
        """Check if provided password matches the hash. Client role is passwordless."""
        if self.role == 'client':
            return True
        return check_password_hash(self.password_hash, password)
    
    def generate_token(self) -> str:
        """Generate JWT token for the user."""
        payload = {
            'user_id': self.user_id,
            'username': self.username,
            'role': self.role,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7),  # Token expires in 7 days
            'iat': datetime.datetime.utcnow()
        }
        return jwt.encode(payload, SECRET_KEY, algorithm='HS256')
    
    def to_dict(self) -> Dict:
        """Convert user to dictionary (without password)."""
        return {
            'user_id': self.user_id,
            'username': self.username,
            'role': self.role,
            'created_at': self.created_at.isoformat()
        }


class UserStore:
    """In-memory user storage (in production, use a database)."""
    
    def __init__(self):
        """Initialize user store with default users."""
        self.users: Dict[str, User] = {}
        self._initialize_default_users()
    
    def _initialize_default_users(self):
        """Initialize default expert and client users."""
        # Expert user
        expert = User(
            username='expert',
            password='expert123',
            role='expert',
            user_id='expert_001'
        )
        self.users[expert.username] = expert
        
        # Client user (Passwordless)
        client = User(
            username='client',
            password='', # Not used for client
            role='client',
            user_id='client_001'
        )
        self.users[client.username] = client
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        return self.users.get(username)
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by user ID."""
        for user in self.users.values():
            if user.user_id == user_id:
                return user
        return None
    
    def add_user(self, user: User) -> bool:
        """Add a new user."""
        if user.username in self.users:
            return False
        self.users[user.username] = user
        return True


# Global user store instance
_user_store = None


def get_user_store() -> UserStore:
    """Get or create the global user store instance."""
    global _user_store
    if _user_store is None:
        _user_store = UserStore()
    return _user_store


def verify_token(token: str) -> Optional[Dict]:
    """
    Verify JWT token and return payload.
    
    Args:
        token: JWT token string
        
    Returns:
        Token payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
