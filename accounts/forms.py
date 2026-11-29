from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import User, Company


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True, max_length=150)
    last_name = forms.CharField(required=True, max_length=150)
    role = forms.ChoiceField(
        choices=[
            (User.ROLE_EMPLOYEE, "Regular employee"),
            (User.ROLE_ADMIN, "Company admin / company owner"),
        ],
    )

    class Meta:
        model = User
        fields = [
            "username", "first_name", "last_name", "email", "role",
            "password1", "password2",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field, forms.ChoiceField):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email

    def clean_username(self):
        username = self.cleaned_data.get("username", "").strip()
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("This username is already taken.")
        return username


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "contact_number", "department", "profile_photo"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != "profile_photo":
                field.widget.attrs["class"] = "form-control"

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        if User.objects.exclude(pk=self.instance.pk).filter(email__iexact=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name", "address", "code"]
        widgets = {
            "address": forms.Textarea(attrs={"rows": 3, "placeholder": "Enter company address"}),
            "code": forms.TextInput(attrs={"placeholder": "e.g. CMP-A83B1C"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")

    def clean_code(self):
        code = (self.cleaned_data.get("code") or "").strip().upper()
        if not code:
            raise ValidationError("A company join code is required.")
        queryset = Company.objects.filter(code__iexact=code)
        if self.instance and self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise ValidationError("That join code is already in use. Choose a different one.")
        return code


class CompanyJoinForm(forms.Form):
    company_code = forms.CharField(
        label="Company Code",
        max_length=32,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. CMP-A83B1C"}),
    )


class CompanyRegistrationRequestForm(forms.Form):
    company_name = forms.CharField(
        label="Company name",
        max_length=200,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter your company name"}),
    )
    address = forms.CharField(
        label="Company address (optional)",
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Enter the company address"}),
    )
