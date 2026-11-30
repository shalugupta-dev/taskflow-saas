
from django.contrib import admin
from .models import (
    Task,
    Comment,
    ActivityLog,
    Notification,
)


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    fields = ("user", "content", "created_at")
    readonly_fields = ("created_at",)
    autocomplete_fields = ("user",)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "project",
        "assigned_to",
        "status",
        "priority",
        "due_date",
        "created_at",
    )
    list_filter = (
        "status",
        "priority",
        "due_date",
        "created_at",
    )
    search_fields = (
        "title",
        "description",
        "project__name",
        "assigned_to__username",
    )
    autocomplete_fields = (
        "project",
        "assigned_to",
        "created_by",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    inlines = [CommentInline]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        "task",
        "user",
        "created_at",
    )
    search_fields = (
        "task__title",
        "user__username",
        "content",
    )
    list_filter = ("created_at",)
    autocomplete_fields = ("task", "user")
    readonly_fields = ("created_at",)


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = (
        "action",
        "workspace",
        "user",
        "created_at",
    )
    search_fields = (
        "action",
        "workspace__name",
        "user__username",
    )
    list_filter = ("created_at",)
    autocomplete_fields = ("workspace", "user")
    readonly_fields = ("created_at",)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        "message",
        "user",
        "is_read",
        "created_at",
    )
    list_filter = ("is_read", "created_at")
    search_fields = (
        "message",
        "user__username",
        "user__email",
    )
    autocomplete_fields = ("user",)
    readonly_fields = ("created_at",)
