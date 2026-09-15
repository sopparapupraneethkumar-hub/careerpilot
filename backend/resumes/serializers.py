from rest_framework import serializers

class ResumeUploadSerializer(serializers.Serializer):
    file = serializers.FileField(required=True)

class ResumeResponseSerializer(serializers.Serializer):
    id = serializers.CharField()
    user_id = serializers.CharField()
    filename = serializers.CharField()
    file_path = serializers.CharField()
    file_size = serializers.IntegerField()
    parsed_text = serializers.CharField(required=False)
    extracted_data = serializers.DictField(required=False)
    ats_score = serializers.DictField(required=False)
    processing_status = serializers.CharField()
    created_at = serializers.CharField()
    updated_at = serializers.CharField()

class ResumeUpdateStructuredSerializer(serializers.Serializer):
    full_name = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True)
    skills = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    education = serializers.ListField(child=serializers.DictField(), required=False, default=list)
    experience = serializers.ListField(child=serializers.DictField(), required=False, default=list)
    projects = serializers.ListField(child=serializers.DictField(), required=False, default=list)
    certifications = serializers.ListField(child=serializers.DictField(), required=False, default=list)
