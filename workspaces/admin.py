
from django.contrib import admin
from .models import Workspace, Membership


class MembershipInline(admin.TabularInline):
    model = Membership
    extra = 0
    autocomplete_fields = ("user",)
    readonly_fields = ("joined_at",)


@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slug",
        "owner",
        "created_at",
    )
    search_fields = (
        "name",
        "slug",
        "owner__username",
        "owner__email",
    )
    list_filter = ("created_at",)
    readonly_fields = ("created_at", "updated_at")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("owner",)
    inlines = [MembershipInline]


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = (
        "workspace",
        "user",
        "role",
        "joined_at",
    )
    list_filter = ("role", "joined_at")
    search_fields = (
        "workspace__name",
        "user__username",
        "user__email",
    )
    autocomplete_fields = ("workspace", "user")
    readonly_fields = ("joined_at",)
