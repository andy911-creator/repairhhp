from django import forms
from django.core.exceptions import ValidationError
from .models import StaffMember


class StaffMemberForm(forms.ModelForm):
    """Form for creating and updating staff members."""
    
    class Meta:
        model = StaffMember
        fields = [
            'user',
            'first_name',
            'last_name',
            'email',
            'phone',
            'department',
            'title',
            'hire_date',
            'photo',
            'bio',
            'is_active',
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First Name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last Name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@example.com'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+1 (555) 123-4567'
            }),
            'department': forms.Select(attrs={
                'class': 'form-select'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Job Title'
            }),
            'hire_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'photo': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Brief biography or description...'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'user': forms.Select(attrs={
                'class': 'form-select'
            }),
        }
    
    def clean_email(self):
        """Validate email uniqueness if provided."""
        email = self.cleaned_data.get('email')
        if email:
            qs = StaffMember.objects.filter(email=email)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError('A staff member with this email already exists.')
        return email
    
    def clean_photo(self):
        """Validate photo file size."""
        photo = self.cleaned_data.get('photo')
        if photo:
            # Limit file size to 5MB
            if photo.size > 5 * 1024 * 1024:
                raise ValidationError('Image file size cannot exceed 5MB.')
        return photo
    
    def clean(self):
        """Additional validation."""
        cleaned_data = super().clean()
        first_name = cleaned_data.get('first_name')
        
        if first_name and not first_name.strip():
            self.add_error('first_name', 'First name cannot be empty or just whitespace.')
        
        return cleaned_data


class StaffSearchForm(forms.Form):
    """Form for searching staff members."""
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search by name or title...'
        })
    )
    department = forms.ChoiceField(
        required=False,
        choices=[('', 'All Departments')] + StaffMember.DEPARTMENT_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )