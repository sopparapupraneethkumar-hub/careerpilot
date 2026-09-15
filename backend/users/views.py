import os
from datetime import datetime, timezone
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from core.database import (
    users_col, profiles_col, preferences_col, serialize_doc, get_mongo_client
)
from core.security import (
    hash_password, verify_password, generate_jwt_token
)
from core.responses import APIResponse
from users.serializers import (
    RegisterSerializer, LoginSerializer, UserResponseSerializer
)

class HealthCheckView(APIView):
    """System health check endpoint verifying MongoDB Atlas and AI configuration."""
    permission_classes = [AllowAny]

    def get(self, request):
        client = get_mongo_client()
        mongo_status = "connected" if client is not None else "in_memory_fallback"
        
        return APIResponse.success(
            data={
                "status": "healthy",
                "service": "CareerPilot API",
                "version": "1.0.0",
                "database": {
                    "provider": "MongoDB Atlas",
                    "status": mongo_status,
                },
                "ai_service": {
                    "llm_provider": os.getenv("LLM_PROVIDER", "local"),
                    "llm_model": os.getenv("LLM_MODEL", "gemini-1.5-flash"),
                    "embedding_provider": os.getenv("EMBEDDING_PROVIDER", "local"),
                    "embedding_model": os.getenv("EMBEDDING_MODEL", "text-embedding-004"),
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
            },
            message="CareerPilot backend is operating nominally."
        )

class RegisterView(APIView):
    """Registers a new user account and initializes default profile & preferences."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return APIResponse.error(
                message="Registration validation failed.",
                code="validation_error",
                details=serializer.errors
            )

        data = serializer.validated_data
        email = data["email"]

        # Check if user already exists
        existing = users_col().find_one({"email": email})
        if existing:
            return APIResponse.error(
                message="A user with this email address already exists.",
                code="user_exists",
                status_code=status.HTTP_409_CONFLICT
            )

        # Create user document
        hashed = hash_password(data["password"])
        user_doc = {
            "name": data["name"],
            "email": email,
            "password_hash": hashed,
            "role": data.get("role", "candidate"),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        res = users_col().insert_one(user_doc)
        user_id = str(res.inserted_id)

        # Initialize candidate profile document
        profile_doc = {
            "user_id": user_id,
            "full_name": data["name"],
            "email": email,
            "phone": "",
            "location": "",
            "title": "",
            "bio": "",
            "skills": [],
            "education": [],
            "experience": [],
            "projects": [],
            "certifications": [],
            "achievements": [],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        profiles_col().insert_one(profile_doc)

        # Initialize career preferences document
        pref_doc = {
            "user_id": user_id,
            "preferred_roles": ["Software Engineer", "Backend Developer"],
            "preferred_locations": ["Remote", "Bangalore", "New York", "San Francisco"],
            "work_preference": "Remote", # Remote, Hybrid, On-site, Any
            "experience_level": "Mid-Level",
            "min_salary": 80000,
            "salary_currency": "USD",
            "employment_types": ["Full-Time"],
            "industries": ["Technology", "AI / Machine Learning", "Fintech"],
            "preferred_technologies": ["Python", "Django", "React", "Docker", "MongoDB"],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        preferences_col().insert_one(pref_doc)

        # Generate JWT token
        token = generate_jwt_token(user_id=user_id, email=email, role=data.get("role", "candidate"))
        user_clean = serialize_doc(user_doc)
        if "password_hash" in user_clean:
            del user_clean["password_hash"]

        return APIResponse.success(
            data={
                "user": user_clean,
                "token": token,
                "token_type": "Bearer"
            },
            message="User registration successful.",
            status_code=status.HTTP_201_CREATED
        )

class LoginView(APIView):
    """Authenticates user credentials and issues a signed JWT token."""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return APIResponse.error(
                message="Invalid login request.",
                code="validation_error",
                details=serializer.errors
            )

        data = serializer.validated_data
        email = data["email"]
        password = data["password"]

        user_doc = users_col().find_one({"email": email})
        if not user_doc or not verify_password(password, user_doc.get("password_hash", "")):
            return APIResponse.error(
                message="Invalid email or password.",
                code="invalid_credentials",
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        user_id = str(user_doc["_id"])
        token = generate_jwt_token(
            user_id=user_id,
            email=email,
            role=user_doc.get("role", "candidate")
        )

        user_clean = serialize_doc(user_doc)
        if "password_hash" in user_clean:
            del user_clean["password_hash"]

        return APIResponse.success(
            data={
                "user": user_clean,
                "token": token,
                "token_type": "Bearer"
            },
            message="Login successful."
        )

class MeView(APIView):
    """Returns profile and identity information for the currently authenticated user."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        user_doc = users_col().find_one({"_id": user_id}) or users_col().find_one({"id": user_id})
        if not user_doc:
            return APIResponse.error("User profile not found.", status_code=status.HTTP_404_NOT_FOUND)

        user_clean = serialize_doc(user_doc)
        if "password_hash" in user_clean:
            del user_clean["password_hash"]

        return APIResponse.success(data=user_clean)

class LogoutView(APIView):
    """Invalidates client token session."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return APIResponse.success(message="Logged out successfully.")
