from rest_framework import serializers

class ApplicationSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    user_id = serializers.CharField(read_only=True)
    job_id = serializers.CharField(required=True)
    status = serializers.ChoiceField(
        choices=["Saved", "Applied", "Assessment", "Interview", "Offer", "Rejected", "Withdrawn"],
        default="Saved"
    )
    applied_date = serializers.CharField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True, default="")
    interview_date = serializers.CharField(required=False, allow_null=True)
    next_action = serializers.CharField(required=False, allow_blank=True, default="")
    job = serializers.DictField(read_only=True)
    status_history = serializers.ListField(read_only=True)
    created_at = serializers.CharField(read_only=True)
    updated_at = serializers.CharField(read_only=True)

class ApplicationCreateSerializer(serializers.Serializer):
    job_id = serializers.CharField(required=True)
    status = serializers.ChoiceField(
        choices=["Saved", "Applied", "Assessment", "Interview", "Offer", "Rejected", "Withdrawn"],
        default="Saved"
    )
    notes = serializers.CharField(required=False, allow_blank=True, default="")
    applied_date = serializers.CharField(required=False, allow_null=True)
    next_action = serializers.CharField(required=False, allow_blank=True, default="")

class ApplicationUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=["Saved", "Applied", "Assessment", "Interview", "Offer", "Rejected", "Withdrawn"],
        required=False
    )
    notes = serializers.CharField(required=False, allow_blank=True)
    applied_date = serializers.CharField(required=False, allow_null=True)
    interview_date = serializers.CharField(required=False, allow_null=True)
    next_action = serializers.CharField(required=False, allow_blank=True)
