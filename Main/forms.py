
from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.forms import UserCreationForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth.models import User
from .models import Review, Recipe


def NotUsed(email):
    if User.objects.filter(email__iexact=email).exists():
        raise forms.ValidationError("An account with this email already exists.")


class LoginForm(forms.Form):
    email = forms.EmailField(required=True)
    password = forms.CharField(widget=forms.PasswordInput, required=True)

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request
        self.user_cache = None

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if not email or not password:
            return cleaned_data

        email = email.strip().lower()

        user_model = get_user_model()
        user = user_model.objects.filter(email__iexact=email).first()
        if user is None:
            raise forms.ValidationError("Invalid email or password.")

        authenticated_user = authenticate(
            self.request,
            username=user.get_username(),
            password=password,
        )
        if authenticated_user is None:
            raise forms.ValidationError("Invalid email or password.")

        self.user_cache = authenticated_user
        return cleaned_data

    def get_user(self):
        return self.user_cache


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    email = forms.EmailField(required=True, validators=[NotUsed])

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "last_name", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        email = self.cleaned_data["email"].strip().lower()
        user.email = email
        user.username = email
        if commit:
            user.save()
        return user


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-select'}),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'maxlength': '100',
                'placeholder': 'Write your review (max 100 characters)',
                'style': 'resize: none;'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['comment'].max_length = 100


class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        fields = ['title', 'image_url', 'description', 'ingredients', 'instructions', 'category']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'image_url': forms.URLInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'ingredients': forms.Textarea(attrs={'class': 'form-control', 'rows': 6, 'placeholder': 'Enter each ingredient on a new line'}),
            'instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 8, 'placeholder': 'Enter step-by-step instructions'}),
            'category': forms.Select(attrs={'class': 'form-select'}, choices=Recipe.Category.choices),
        }


class PasswordResetEmailForm(PasswordResetForm):
    """Custom password reset form that uses email to find user."""
    email = forms.EmailField(label="Email", max_length=254)

    def clean_email(self):
        email = self.cleaned_data.get('email').strip().lower()
        if not User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("No user found with this email address.")
        return email

    def save(self, *args, **kwargs):
        """Override to use lowercase email."""
        email = self.cleaned_data['email'].strip().lower()
        self.cleaned_data['email'] = email
        return super().save(*args, **kwargs)