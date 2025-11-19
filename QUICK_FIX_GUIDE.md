# Quick Fix Guide - Priority Order

## 1️⃣ IMMEDIATE (Do First - 30 minutes)

### Fix #1: Remove Duplicate URL Route
**File:** `tickets/urls.py`
- Delete line: `path('<int:id>/', views.ticket_detail, name='ticket_detail'),`
- Keep only: `path('<int:pk>/', views.ticket_detail, name='detail'),`

### Fix #2: Secure Settings
**File:** `repairpro/settings.py`
- Create `.env` file at project root with:
  ```
  SECRET_KEY=your-super-secret-key-here-change-this-immediately
  DEBUG=False
  ALLOWED_HOSTS=localhost,127.0.0.1
  DATABASE_URL=sqlite:///db.sqlite3
  ```
- Replace lines 26-30 with:
  ```python
  import os
  SECRET_KEY = os.getenv('SECRET_KEY')
  DEBUG = os.getenv('DEBUG', 'False') == 'True'
  ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost').split(',')
  ```

### Fix #3: Remove Duplicate Import
**File:** `core/models.py` - Line 2
- DELETE: `from django.contrib.auth.models import User`
- This line shadows AbstractUser

---

## 2️⃣ HIGH PRIORITY (Next - 1 hour)

### Fix #4: Add Error Handling to Exports
**File:** `core/views.py`
Wrap `export_tickets_to_excel` and `export_tickets_to_pdf` functions with try-except:
```python
@login_required
def export_tickets_to_excel(request):
    try:
        # existing code here...
    except Exception as e:
        logger.error(f"Excel export failed: {str(e)}")
        return HttpResponseForbidden(f"Error: {str(e)}")
```

### Fix #5: Register All App URLs
**File:** `repairpro/urls.py`
Replace with:
```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('search/', include(('search.urls', 'search'), namespace='search')),
    path('staff/', include(('staff.urls', 'staff'), namespace='staff')),
    path('customers/', include(('customers.urls', 'customers'), namespace='customers')),
    path('inventory/', include(('inventory.urls', 'inventory'), namespace='inventory')),
    path('invoices/', include(('invoices.urls', 'invoices'), namespace='invoices')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
```

### Fix #6: Add File Size Validation
**File:** `core/models.py`
Add before DocumentUpload class:
```python
from django.core.exceptions import ValidationError

def validate_file_size(file):
    """Max 50MB"""
    max_size = 50 * 1024 * 1024
    if file.size > max_size:
        raise ValidationError(f'Max 50MB. Current: {file.size / (1024*1024):.2f}MB')
```

Then modify DocumentUpload.file field:
```python
file = models.FileField(
    upload_to='documents/%Y/%m/%d/',
    validators=[
        FileExtensionValidator(allowed_extensions=['pdf', 'xlsx', 'xls', 'csv']),
        validate_file_size,  # ADD THIS
    ],
    help_text=_('Upload PDF, Excel, or CSV files only (max 50MB)')
)
```

---

## 3️⃣ MEDIUM PRIORITY (Do Soon - 2 hours)

### Fix #7: Create Permission Mixins
**File:** `core/views.py` - Add at top of file:
```python
from django.http import HttpResponseForbidden

class ManagerOrAdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.groups.filter(name__in=['Manager', 'Admin']).exists()
    
    def handle_no_permission(self):
        return HttpResponseForbidden("Permission denied")
```

Then use in DocumentListView:
```python
class DocumentListView(LoginRequiredMixin, ManagerOrAdminRequiredMixin, ListView):
    # ... rest unchanged
```

### Fix #8: Add Logging
**File:** `repairpro/settings.py`
Add at end:
```python
import logging

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'repairpro.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 5,
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'core': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
```

Then create `logs/` directory and use in views:
```python
import logging
logger = logging.getLogger(__name__)

# In DocumentUploadView.form_valid():
logger.info(f"User {self.request.user} uploaded: {form.instance.title}")
```

### Fix #9: Enhance Form Validation
**File:** `core/forms.py`
Add custom clean methods:
```python
def clean_title(self):
    title = self.cleaned_data.get('title')
    if len(title) < 3:
        raise ValidationError("Title must be at least 3 characters")
    return title

def clean_file(self):
    file = self.cleaned_data.get('file')
    if file and file.size > 50 * 1024 * 1024:
        raise ValidationError("File exceeds 50MB limit")
    return file
```

---

## Testing Commands

After fixes, run these:
```bash
# Check for errors
python manage.py check --deploy

# Test URL routing
python manage.py shell
>>> from django.urls import reverse
>>> reverse('ticket_detail', args=[1])  # Should work

# Test exports manually
# Visit: http://localhost:8000/export/tickets/excel/
```

---

## Files Modified Summary
- `repairpro/settings.py` - Security config
- `repairpro/urls.py` - App registration
- `tickets/urls.py` - Remove duplicate
- `core/models.py` - Add validation, remove import
- `core/views.py` - Error handling, logging
- `core/forms.py` - Form validation
- `.env` - NEW file needed

---

## Before Going to Production
✅ Run: `python manage.py check --deploy`
✅ Set DEBUG=False in .env
✅ Backup your database
✅ Test all PDF/Excel exports with sample data
✅ Verify file uploads work correctly
✅ Test permission-based access on all sensitive views
