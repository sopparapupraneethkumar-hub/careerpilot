from datetime import datetime, timezone
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from core.database import profiles_col, preferences_col, serialize_doc
from core.responses import APIResponse
from core.security import enforce_user_isolation
from profiles.serializers import CandidateProfileSerializer, CareerPreferencesSerializer

class ProfileView(APIView):
    """Candidate profile retrieve and update endpoint."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        profile = profiles_col().find_one({"user_id": user_id})
        if not profile:
            # Auto-create if not exists
            profile = {
                "user_id": user_id,
                "full_name": request.user.name,
                "email": request.user.email,
                "skills": [],
                "education": [],
                "experience": [],
                "projects": [],
                "certifications": [],
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
            res = profiles_col().insert_one(profile)
            profile["_id"] = res.inserted_id

        return APIResponse.success(data=serialize_doc(profile))

    def patch(self, request):
        user_id = request.user.id
        serializer = CandidateProfileSerializer(data=request.data, partial=True)
        if not serializer.is_valid():
            return APIResponse.error(
                message="Profile update validation failed.",
                code="validation_error",
                details=serializer.errors
            )

        update_data = serializer.validated_data
        update_data["updated_at"] = datetime.now(timezone.utc).isoformat()

        profiles_col().update_one(
            {"user_id": user_id},
            {"$set": update_data},
            upsert=True
        )

        updated_profile = profiles_col().find_one({"user_id": user_id})
        return APIResponse.success(
            data=serialize_doc(updated_profile),
            message="Profile updated successfully."
        )

class PreferencesView(APIView):
    """Career preferences retrieve and update endpoint."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        pref = preferences_col().find_one({"user_id": user_id})
        if not pref:
            pref = {
                "user_id": user_id,
                "preferred_roles": ["Software Engineer", "Backend Developer"],
                "preferred_locations": ["Remote"],
                "work_preference": "Remote",
                "experience_level": "Mid-Level",
                "min_salary": 80000,
                "salary_currency": "USD",
                "employment_types": ["Full-Time"],
                "industries": ["Technology"],
                "preferred_technologies": [],
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
            res = preferences_col().insert_one(pref)
            pref["_id"] = res.inserted_id

        return APIResponse.success(data=serialize_doc(pref))

    def patch(self, request):
        user_id = request.user.id
        serializer = CareerPreferencesSerializer(data=request.data, partial=True)
        if not serializer.is_valid():
            return APIResponse.error(
                message="Preferences validation failed.",
                code="validation_error",
                details=serializer.errors
            )

        update_data = serializer.validated_data
        update_data["updated_at"] = datetime.now(timezone.utc).isoformat()

        preferences_col().update_one(
            {"user_id": user_id},
            {"$set": update_data},
            upsert=True
        )

        updated_pref = preferences_col().find_one({"user_id": user_id})
        return APIResponse.success(
            data=serialize_doc(updated_pref),
            message="Career preferences updated successfully."
        )

class SkillsTaxonomyView(APIView):
    """Returns curated taxonomy of in-demand tech skills by domain."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        taxonomy = {
            "Languages": ["Python", "JavaScript", "TypeScript", "Go", "Java", "C++", "Rust", "SQL", "HTML/CSS"],
            "Backend Frameworks": ["Django", "FastAPI", "Flask", "Node.js", "Express.js", "Spring Boot", "Ruby on Rails", "ASP.NET Core"],
            "Frontend Frameworks": ["React", "Next.js", "Vue.js", "Angular", "Tailwind CSS", "Redux", "GraphQL"],
            "Databases & Storage": ["MongoDB", "PostgreSQL", "Redis", "MySQL", "DynamoDB", "Elasticsearch", "Neo4j"],
            "Cloud & DevOps": ["AWS", "Docker", "Kubernetes", "Google Cloud (GCP)", "Microsoft Azure", "CI/CD", "Terraform", "Linux"],
            "AI & Data Science": ["PyTorch", "TensorFlow", "LangChain", "LangGraph", "RAG", "Vector Search", "Pandas", "Scikit-Learn", "OpenAI API", "Hugging Face"],
            "Tools & Architecture": ["Git", "REST APIs", "Microservices", "System Design", "Agile/Scrum", "Jest", "Pytest"]
        }
        return APIResponse.success(data=taxonomy)
