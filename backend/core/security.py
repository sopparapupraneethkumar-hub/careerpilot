import hmac
import hashlib
import jwt
import bcrypt
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any, Tuple
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework import exceptions
from core.database import users_col, serialize_doc

logger = logging.getLogger(__name__)

def hash_password(password: str) -> str:
    """Hashes a plaintext password using bcrypt with random salt."""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plaintext password against a bcrypt hash."""
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception as e:
        logger.error(f"Password verification error: {e}")
        return False

def generate_jwt_token(user_id: str, email: str, role: str = "candidate", extra_claims: Optional[Dict[str, Any]] = None) -> str:
    """Generates a secure signed JWT token containing user identity claims."""
    now = datetime.now(timezone.utc)
    expiration = now + timedelta(hours=getattr(settings, "JWT_EXPIRATION_HOURS", 72))
    
    payload = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int(expiration.timestamp()),
    }
    if extra_claims:
        payload.update(extra_claims)
        
    secret = getattr(settings, "JWT_SECRET", "careerpilot-jwt-secure-signing-secret-key-32chars")
    algorithm = getattr(settings, "JWT_ALGORITHM", "HS256")
    return jwt.encode(payload, secret, algorithm=algorithm)

def decode_jwt_token(token: str) -> Dict[str, Any]:
    """Decodes and cryptographically validates a JWT token."""
    secret = getattr(settings, "JWT_SECRET", "careerpilot-jwt-secure-signing-secret-key-32chars")
    algorithm = getattr(settings, "JWT_ALGORITHM", "HS256")
    try:
        payload = jwt.decode(token, secret, algorithms=[algorithm])
        return payload
    except jwt.ExpiredSignatureError:
        raise exceptions.AuthenticationFailed("Authentication token has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise exceptions.AuthenticationFailed("Invalid authentication token.")

class AuthenticatedUser:
    """Lightweight user object attached to request representing MongoDB user record."""
    def __init__(self, user_doc: Dict[str, Any]):
        self.id = str(user_doc.get("_id") or user_doc.get("id"))
        self.email = user_doc.get("email")
        self.name = user_doc.get("name", self.email.split("@")[0] if self.email else "User")
        self.role = user_doc.get("role", "candidate")
        self.is_authenticated = True
        self.raw_doc = user_doc

    def __str__(self):
        return f"User({self.id}, {self.email})"

    @property
    def pk(self):
        return self.id

class JWTRestAuthentication(BaseAuthentication):
    """DRF Authentication handler enforcing secure JWT bearer tokens."""
    def authenticate(self, request) -> Optional[Tuple[AuthenticatedUser, str]]:
        auth_header = request.headers.get("Authorization") or request.META.get("HTTP_AUTHORIZATION")
        if not auth_header:
            return None

        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return None

        token = parts[1]
        payload = decode_jwt_token(token)
        user_id = payload.get("sub")
        if not user_id:
            raise exceptions.AuthenticationFailed("Invalid token subject.")

        user_doc = users_col().find_one({"_id": user_id})
        if not user_doc:
            # Check by string id if not matched by ObjectId
            user_doc = users_col().find_one({"id": user_id})
        if not user_doc:
            raise exceptions.AuthenticationFailed("User record associated with token does not exist.")

        auth_user = AuthenticatedUser(user_doc)
        return (auth_user, token)

class JWTAuthenticationMiddleware:
    """Standard Django middleware attaching authenticated user to request.user."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            try:
                payload = decode_jwt_token(token)
                user_id = payload.get("sub")
                if user_id:
                    user_doc = users_col().find_one({"_id": user_id}) or users_col().find_one({"id": user_id})
                    if user_doc:
                        request.user = AuthenticatedUser(user_doc)
            except Exception:
                pass
        return self.get_response(request)

def enforce_user_isolation(current_user: AuthenticatedUser, resource_user_id: Any) -> None:
    """Enforces strict multi-tenant isolation. Raises PermissionDenied if accessing another user's data."""
    if not current_user or not getattr(current_user, "id", None):
        raise exceptions.NotAuthenticated("User authentication required.")
    
    if str(current_user.id) != str(resource_user_id):
        logger.warning(f"Data isolation violation attempt: User {current_user.id} tried to access resource of {resource_user_id}")
        raise exceptions.PermissionDenied("Access denied: You do not have permission to view or modify this resource.")
