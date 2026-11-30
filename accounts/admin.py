
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        "username",
        "email",
        "full_name",
        "is_staff",
        "is_active",
    )

    search_fields = (
        "username",
        "email",
        "full_name",
    )

    fieldsets = UserAdmin.fieldsets + (
        (
            "Additional Information",
            {
                "fields": (
                    "full_name",
                    "profile_picture",
                    "job_title",
                    "bio",
                )
            }
        ),
    )
