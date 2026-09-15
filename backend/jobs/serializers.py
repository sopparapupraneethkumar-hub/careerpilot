from rest_framework import serializers

class JobSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    external_id = serializers.CharField(required=False)
    title = serializers.CharField(required=True)
    company = serializers.CharField(required=True)
    location = serializers.CharField(required=False, default="Remote")
    salary = serializers.CharField(required=False, allow_blank=True, default="")
    experience = serializers.CharField(required=False, default="Not specified")
    employment_type = serializers.CharField(required=False, default="Full-Time")
    industry = serializers.CharField(required=False, default="Technology")
    description = serializers.CharField(required=False, default="")
    required_skills = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    preferred_skills = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    responsibilities = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    qualifications = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    technologies = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    source = serializers.CharField(required=False, default="manual")
    application_url = serializers.CharField(required=False, allow_blank=True, default="")
    posted_date = serializers.CharField(required=False)
    fingerprint = serializers.CharField(required=False)
    match_score = serializers.FloatField(required=False, allow_null=True)
    is_saved = serializers.BooleanField(required=False, default=False)
    application_status = serializers.CharField(required=False, allow_null=True)

class JobSearchQuerySerializer(serializers.Serializer):
    q = serializers.CharField(required=False, allow_blank=True, default="")
    role = serializers.CharField(required=False, allow_blank=True, default="")
    location = serializers.CharField(required=False, allow_blank=True, default="")
    work_preference = serializers.CharField(required=False, allow_blank=True, default="")
    experience = serializers.CharField(required=False, allow_blank=True, default="")
    skills = serializers.CharField(required=False, allow_blank=True, default="")
    min_match_score = serializers.FloatField(required=False, default=0.0)
    source = serializers.CharField(required=False, allow_blank=True, default="")
    sort = serializers.CharField(required=False, default="match_score") # match_score, latest, salary
    page = serializers.IntegerField(required=False, default=1)
    page_size = serializers.IntegerField(required=False, default=12)

class JobManualImportSerializer(serializers.Serializer):
    title = serializers.CharField(required=True)
    company = serializers.CharField(required=True)
    description = serializers.CharField(required=True)
    location = serializers.CharField(required=False, default="Remote")
    salary = serializers.CharField(required=False, allow_blank=True, default="")
    experience = serializers.CharField(required=False, default="Not specified")
    employment_type = serializers.CharField(required=False, default="Full-Time")
    required_skills = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    preferred_skills = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    application_url = serializers.CharField(required=False, allow_blank=True, default="")

class JobUrlImportSerializer(serializers.Serializer):
    url = serializers.URLField(required=True)
