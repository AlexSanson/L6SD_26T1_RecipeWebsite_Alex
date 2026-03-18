from django import forms
from django.contrib import admin
from django.contrib.admin.forms import AdminAuthenticationForm
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Recipe, Review


class EmailAdminAuthenticationForm(AdminAuthenticationForm):
	username = forms.CharField(label="Email", max_length=254)

	def clean(self):
		email = self.cleaned_data.get("username")
		password = self.cleaned_data.get("password")

		if not email or not password:
			return self.cleaned_data

		user_model = get_user_model()
		user = user_model.objects.filter(email__iexact=email.strip()).first()
		if user is None:
			raise forms.ValidationError(
				self.error_messages["invalid_login"],
				code="invalid_login",
				params={"username": self.username_field.verbose_name},
			)

		self.user_cache = authenticate(
			self.request,
			username=user.get_username(),
			password=password,
		)
		if self.user_cache is None:
			raise forms.ValidationError(
				self.error_messages["invalid_login"],
				code="invalid_login",
				params={"username": self.username_field.verbose_name},
			)

		self.confirm_login_allowed(self.user_cache)
		return self.cleaned_data


class AdminEmailUserCreationForm(UserCreationForm):
	email = forms.EmailField(required=True)
	first_name = forms.CharField(max_length=150, required=False)
	last_name = forms.CharField(max_length=150, required=False)

	class Meta(UserCreationForm.Meta):
		model = User
		fields = ("email", "first_name", "last_name")

	def clean_email(self):
		return self.cleaned_data["email"].strip().lower()

	def save(self, commit=True):
		user = super().save(commit=False)
		email = self.cleaned_data["email"].strip().lower()
		user.email = email
		user.username = email
		if commit:
			user.save()
		return user


try:
	admin.site.unregister(User)
except admin.sites.NotRegistered:
	pass


# admin.site.login_form = EmailAdminAuthenticationForm


@admin.register(User)
class EmailUserAdmin(UserAdmin):
	add_form = AdminEmailUserCreationForm
	list_display = ("email", "first_name", "last_name", "is_staff", "is_active")
	ordering = ("email",)
	search_fields = ("email", "first_name", "last_name")
	readonly_fields = ("username",)

	fieldsets = (
		(None, {"fields": ("email", "password")}),
		("Personal info", {"fields": ("first_name", "last_name")}),
		("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
		("Important dates", {"fields": ("last_login", "date_joined")}),
		("Internal", {"fields": ("username",)}),
	)

	add_fieldsets = (
		(
			None,
			{
				"classes": ("wide",),
				"fields": ("email", "first_name", "last_name", "password1", "password2", "is_staff", "is_superuser", "is_active"),
			},
		),
	)

	def save_model(self, request, obj, form, change):
		if obj.email:
			normalized_email = obj.email.strip().lower()
			obj.email = normalized_email
			obj.username = normalized_email
		super().save_model(request, obj, form, change)


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
	list_display = ("title", "category", "uploaded")
	search_fields = ("title", "description", "ingredients", "category")
	list_filter = ("category", "uploaded")
	ordering = ("-uploaded",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
	list_display = ("recipe", "user", "rating", "created_at")
	search_fields = ("recipe__title", "user__username", "comment")
	list_filter = ("rating", "created_at")
	ordering = ("-created_at",)
