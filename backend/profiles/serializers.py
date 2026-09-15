from rest_framework import serializers

class EducationItemSerializer(serializers.Serializer):
    institution = serializers.CharField(required=True)
    degree = serializers.CharField(required=True)
    field_of_study = serializers.CharField(required=False, default="")
    start_year = serializers.CharField(required=False, default="")
    end_year = serializers.CharField(required=False, default="")
    grade = serializers.CharField(required=False, default="")
    description = serializers.CharField(required=False, default="")

class ExperienceItemSerializer(serializers.Serializer):
    company = serializers.CharField(required=True)
    role = serializers.CharField(required=True)
    location = serializers.CharField(required=False, default="")
    start_date = serializers.CharField(required=False, default="")
    end_date = serializers.CharField(required=False, default="Present")
    is_current = serializers.BooleanField(required=False, default=False)
    responsibilities = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    technologies = serializers.ListField(child=serializers.CharField(), required=False, default=list)

class ProjectItemSerializer(serializers.Serializer):
    title = serializers.CharField(required=True)
    description = serializers.CharField(required=False, default="")
    technologies = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    github_url = serializers.CharField(required=False, default="")
    live_url = serializers.CharField(required=False, default="")
    highlights = serializers.ListField(child=serializers.CharField(), required=False, default=list)

class CertificationItemSerializer(serializers.Serializer):
    name = serializers.CharField(required=True)
    issuer = serializers.CharField(required=False, default="")
    issue_date = serializers.CharField(required=False, default="")
    credential_url = serializers.CharField(required=False, default="")

class CandidateProfileSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    user_id = serializers.CharField(read_only=True)
    full_name = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True)
    location = serializers.CharField(required=False, allow_blank=True)
    title = serializers.CharField(required=False, allow_blank=True)
    bio = serializers.CharField(required=False, allow_blank=True)
    years_of_experience = serializers.FloatField(required=False, default=0.0)
    skills = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    education = EducationItemSerializer(many=True, required=False, default=list)
    experience = ExperienceItemSerializer(many=True, required=False, default=list)
    projects = ProjectItemSerializer(many=True, required=False, default=list)
    certifications = CertificationItemSerializer(many=True, required=False, default=list)
    achievements = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    linkedin_url = serializers.CharField(required=False, allow_blank=True, default="")
    github_url = serializers.CharField(required=False, allow_blank=True, default="")
    portfolio_url = serializers.CharField(required=False, allow_blank=True, default="")

class CareerPreferencesSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    user_id = serializers.CharField(read_only=True)
    preferred_roles = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    preferred_locations = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    work_preference = serializers.ChoiceField(choices=["Remote", "Hybrid", "On-site", "Any"], default="Remote")
    experience_level = serializers.ChoiceField(choices=["Entry-Level", "Mid-Level", "Senior-Level", "Lead / Staff", "Executive"], default="Mid-Level")
    min_salary = serializers.IntegerField(required=False, default=0)
    salary_currency = serializers.CharField(required=False, default="USD")
    employment_types = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    industries = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    preferred_technologies = serializers.ListField(child=serializers.CharField(), required=False, default=list)
