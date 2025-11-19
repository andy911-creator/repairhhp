import os
import uuid
from django.core.files.storage import FileSystemStorage

class StaffPhotoStorage(FileSystemStorage):
    def get_available_name(self, name, max_length=None):
        """Generate a short UUID-based filename to avoid length issues."""
        ext = os.path.splitext(name)[1]
        filename = f"{uuid.uuid4().hex}{ext}"
        return os.path.join(os.path.dirname(name), filename)