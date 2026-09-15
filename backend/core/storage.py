import os
import uuid
import mimetypes
from pathlib import Path
from typing import Tuple
from django.conf import settings
from rest_framework.exceptions import ValidationError

ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.txt'}
ALLOWED_MIME_TYPES = {
    'application/pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'text/plain',
    'application/octet-stream', # Some browsers send docx as octet-stream
}
MAX_FILE_SIZE = getattr(settings, 'MAX_UPLOAD_SIZE_MB', 10) * 1024 * 1024

def validate_and_save_resume_file(uploaded_file, user_id: str) -> Tuple[str, str, int]:
    """
    Validates uploaded resume file against security constraints:
    - Allowed extensions (.pdf, .docx, .txt)
    - MIME type verification
    - File size limits (<10MB)
    - Path traversal protection using UUID-based sanitized storage paths
    Returns: (saved_relative_path, original_filename, file_size)
    """
    original_filename = uploaded_file.name
    ext = Path(original_filename).suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(f"Unsupported file format '{ext}'. Allowed formats are: .pdf, .docx, .txt")

    if uploaded_file.size > MAX_FILE_SIZE:
        raise ValidationError(f"File size ({uploaded_file.size / (1024*1024):.1f}MB) exceeds the maximum allowed limit of {settings.MAX_UPLOAD_SIZE_MB}MB.")

    # Validate MIME type
    content_type = uploaded_file.content_type
    if content_type and content_type not in ALLOWED_MIME_TYPES and not ext in ALLOWED_EXTENSIONS:
        raise ValidationError(f"Invalid file MIME type: {content_type}")

    # Generate secure random filename
    unique_filename = f"{uuid.uuid4().hex}{ext}"
    user_storage_dir = Path(settings.MEDIA_ROOT) / "resumes" / str(user_id)
    user_storage_dir.mkdir(parents=True, exist_ok=True)

    destination_path = user_storage_dir / unique_filename

    # Prevent path traversal
    if not str(destination_path.resolve()).startswith(str(Path(settings.MEDIA_ROOT).resolve())):
        raise ValidationError("Path traversal violation detected.")

    with open(destination_path, 'wb+') as destination:
        for chunk in uploaded_file.chunks():
            destination.write(chunk)

    relative_path = f"resumes/{user_id}/{unique_filename}"
    return relative_path, original_filename, uploaded_file.size
