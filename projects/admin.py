
from django.contrib import admin
from .models import Project
from tasks.models import Task


class ProjectTaskInline(admin.TabularInline):
    model = Task
    extra = 0
    fields = (
        "title",
        "assigned_to",
        "status",
        "priority",
        "due_date",
    )
    show_change_link = True
    autocomplete_fields = ("assigned_to",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "workspace",
        "status",
        "priority",
        "created_by",
        "due_date",
        "created_at",
    )
    list_filter = (
        "status",
        "priority",
        "created_at",
    )
    search_fields = (
        "name",
        "description",
        "workspace__name",
    )
    autocomplete_fields = (
        "workspace",
        "created_by",
    )
    readonly_fields = (
        "created_at",
        "updated_at",
    )
    inlines = [ProjectTaskInline]
