from django import forms
from .models import Product
from .models import Register
from django.core.exceptions import ValidationError


class RegisterForm(forms.ModelForm):
    class Meta:
        model = Register
        fields = ["name", "email", "password", "phonenumber"]

    # Email validation: only check for duplicates excluding the current instance
    def _init_(self, *args, **kwargs):
        self.instance = kwargs.get('instance', None)
        super()._init_(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data.get("email")
        qs = Register.objects.filter(email=email)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_name(self):
        name = self.cleaned_data.get("name", "").strip()
        if len(name) < 3:
            raise forms.ValidationError("Name must be at least 3 characters long.")
        return name

    def clean_password(self):
        password = self.cleaned_data.get("password", "")
        if len(password) < 6:
            raise forms.ValidationError("Password must be at least 6 characters long.")
        return password

    def clean_phonenumber(self):
        phonenumber = self.cleaned_data.get("phonenumber", "")
        phonenumber_str = str(phonenumber)
        if not phonenumber_str.isdigit():
            raise forms.ValidationError("Phone number must contain only digits.")
        if len(phonenumber_str) != 10:
            raise forms.ValidationError("Phone number must be 10 digits.")
        return phonenumber



class LoginForm(forms.Form):
    Username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get("Username")
        password = cleaned_data.get("password")

        if not Register.objects.filter(name=username).exists():
            raise ValidationError("Username does not exist.")

        user = Register.objects.filter(name=username, password=password).first()
        if not user:
            raise ValidationError("Incorrect password.")

        cleaned_data["user"] = user
        return cleaned_data



class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "__all__"
