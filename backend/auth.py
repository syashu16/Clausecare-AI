"""
JWT Authentication for ClauseCare
Provides JWT token generation, validation, and auth middleware
"""

import os
import jwt
import bcrypt
from datetime import datetime, timedelta
from functools import wraps
from typing import Optional, Dict, Any
from flask import request, jsonify
from dotenv import load_dotenv

load_dotenv()

# Configuration
SECRET_KEY = os.getenv('JWT_SECRET_KEY', os.getenv('SECRET_KEY', 'dev-secret-change-in-production'))
ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE_MINUTES', 60))
USE_SUPABASE_AUTH = os.getenv('USE_SUPABASE_AUTH', 'false').lower() == 'true'


class AuthService:
    """Authentication service for JWT token management"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    @staticmethod
    def create_access_token(
        user_id: str,
        email: str,
        role: str = 'user',
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create JWT access token
        
        Args:
            user_id: User UUID
            email: User email
            role: User role (user, admin, analyst)
            expires_delta: Optional custom expiration
            
        Returns:
            JWT token string
        """
        if expires_delta is None:
            expires_delta = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        expire = datetime.utcnow() + expires_delta
        
        payload = {
            'sub': user_id,
            'email': email,
            'role': role,
            'exp': expire,
            'iat': datetime.utcnow()
        }
        
        return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    @staticmethod
    def decode_token(token: str) -> Optional[Dict[str, Any]]:
        """
        Decode and validate JWT token
        
        Args:
            token: JWT token string
            
        Returns:
            Decoded payload or None if invalid
        """
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    @staticmethod
    def authenticate_supabase(token: str) -> Optional[Dict[str, Any]]:
        """
        Authenticate using Supabase Auth (if enabled)
        
        Args:
            token: Supabase JWT token
            
        Returns:
            User info dict or None
        """
        if not USE_SUPABASE_AUTH:
            return None
        
        try:
            from supabase import create_client
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_KEY')
            
            if not supabase_url or not supabase_key:
                return None
            
            supabase = create_client(supabase_url, supabase_key)
            user = supabase.auth.get_user(token)
            
            if user:
                return {
                    'sub': user.id,
                    'email': user.email,
                    'role': user.user_metadata.get('role', 'user')
                }
        except Exception:
            pass
        
        return None


def get_token_from_request() -> Optional[str]:
    """Extract JWT token from request headers"""
    auth_header = request.headers.get('Authorization')
    
    if auth_header and auth_header.startswith('Bearer '):
        return auth_header.split(' ')[1]
    
    return None


def require_auth(f):
    """
    Decorator to require authentication for endpoint
    Adds 'current_user' to request object with user info
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = get_token_from_request()
        
        if not token:
            # Fallback to X-User-ID header for development
            user_id = request.headers.get('X-User-ID')
            if user_id:
                request.current_user = {
                    'sub': user_id,
                    'email': 'dev@clausecare.ai',
                    'role': 'admin'
                }
                return f(*args, **kwargs)
            
            return jsonify({
                'error': 'Missing authentication',
                'message': 'Authorization header required with Bearer token'
            }), 401
        
        # Try Supabase auth first if enabled
        if USE_SUPABASE_AUTH:
            user_info = AuthService.authenticate_supabase(token)
            if user_info:
                request.current_user = user_info
                return f(*args, **kwargs)
        
        # Fallback to local JWT
        user_info = AuthService.decode_token(token)
        
        if not user_info:
            return jsonify({
                'error': 'Invalid token',
                'message': 'Token is invalid or expired'
            }), 401
        
        request.current_user = user_info
        return f(*args, **kwargs)
    
    return decorated_function


def require_role(*allowed_roles):
    """
    Decorator to require specific role(s)
    Use after @require_auth
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not hasattr(request, 'current_user'):
                return jsonify({'error': 'Authentication required'}), 401
            
            user_role = request.current_user.get('role', 'user')
            
            if user_role not in allowed_roles:
                return jsonify({
                    'error': 'Insufficient permissions',
                    'message': f'Required role: {", ".join(allowed_roles)}'
                }), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def create_auth_routes(app, db_manager):
    """Create authentication routes and attach to Flask app"""
    from flask import Blueprint
    
    auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
    
    @auth_bp.route('/login', methods=['POST'])
    def login():
        """
        Login endpoint
        
        Request:
            {
                "email": "user@example.com",
                "password": "password123"
            }
            
        Response:
            {
                "access_token": "jwt_token",
                "token_type": "bearer",
                "user": {...}
            }
        """
        data = request.get_json()
        
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Email and password required'}), 400
        
        email = data['email']
        password = data['password']
        
        try:
            from backend.database import User
            
            with db_manager.session_scope() as session:
                user = session.query(User).filter_by(email=email).first()
                
                if not user or not user.is_active:
                    return jsonify({'error': 'Invalid credentials'}), 401
                
                if not AuthService.verify_password(password, user.password_hash):
                    return jsonify({'error': 'Invalid credentials'}), 401
                
                # Create access token
                access_token = AuthService.create_access_token(
                    user_id=str(user.id),
                    email=user.email,
                    role=user.role
                )
                
                # Update last login
                user.last_login = datetime.utcnow()
                session.commit()
                
                return jsonify({
                    'access_token': access_token,
                    'token_type': 'bearer',
                    'expires_in': ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                    'user': {
                        'id': str(user.id),
                        'email': user.email,
                        'full_name': user.full_name,
                        'role': user.role
                    }
                }), 200
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @auth_bp.route('/register', methods=['POST'])
    def register():
        """
        Registration endpoint
        
        Request:
            {
                "email": "user@example.com",
                "password": "password123",
                "full_name": "John Doe"
            }
        """
        data = request.get_json()
        
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Email and password required'}), 400
        
        try:
            import uuid
            from backend.database import User
            
            with db_manager.session_scope() as session:
                # Check if user exists
                existing = session.query(User).filter_by(email=data['email']).first()
                if existing:
                    return jsonify({'error': 'Email already registered'}), 400
                
                # Create new user
                user = User(
                    id=uuid.uuid4(),
                    email=data['email'],
                    password_hash=AuthService.hash_password(data['password']),
                    full_name=data.get('full_name', ''),
                    role='user',
                    is_active=True
                )
                
                session.add(user)
                session.commit()
                
                # Create token
                access_token = AuthService.create_access_token(
                    user_id=str(user.id),
                    email=user.email,
                    role=user.role
                )
                
                return jsonify({
                    'access_token': access_token,
                    'token_type': 'bearer',
                    'user': {
                        'id': str(user.id),
                        'email': user.email,
                        'full_name': user.full_name,
                        'role': user.role
                    }
                }), 201
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @auth_bp.route('/me', methods=['GET'])
    @require_auth
    def get_current_user():
        """Get current user info"""
        return jsonify({
            'user': request.current_user
        }), 200
    
    app.register_blueprint(auth_bp)
