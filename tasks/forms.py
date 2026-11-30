
from django import forms
from django.db.models import Q
from django.contrib.auth import get_user_model

from .models import Task, Comment
from projects.models import Project
from workspaces.models import Membership


User = get_user_model()


class TaskForm(forms.ModelForm):

    class Meta:
        model = Task
        fields = [
            "project",
            "title",
            "description",
            "assigned_to",
            "status",
            "priority",
            "due_date",
        ]

        widgets = {
            "project": forms.Select(attrs={
                "class": "form-select",
            }),
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter task title",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Describe the task",
            }),
            "assigned_to": forms.Select(attrs={
                "class": "form-select",
            }),
            "status": forms.Select(attrs={
                "class": "form-select",
            }),
            "priority": forms.Select(attrs={
                "class": "form-select",
            }),
            "due_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date",
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.user = user
        self.fields["assigned_to"].required = False

        if user is not None:

            # Only Owner and Admin workspaces
            manageable_projects = Project.objects.filter(
                Q(workspace__owner=user) |
                Q(
                    workspace__memberships__user=user,
                    workspace__memberships__role__in=["owner", "admin"]
                )
            ).distinct()

            self.fields["project"].queryset = manageable_projects

            project_id = (
                self.data.get("project")
                or self.initial.get("project")
                or getattr(self.instance, "project_id", None)
            )

            if project_id:

                selected_project = manageable_projects.filter(
                    pk=project_id
                ).first()

                if selected_project:

                    workspace = selected_project.workspace

                    member_ids = workspace.memberships.values_list(
                        "user_id",
                        flat=True
                    )

                    self.fields["assigned_to"].queryset = (
                        User.objects.filter(
                            Q(id__in=member_ids) |
                            Q(id=workspace.owner_id)
                        ).distinct()
                    )

                else:
                    self.fields["assigned_to"].queryset = User.objects.none()

            else:
                self.fields["assigned_to"].queryset = User.objects.none()

    def clean(self):

        cleaned_data = super().clean()

        project = cleaned_data.get("project")
        assigned_to = cleaned_data.get("assigned_to")

        if project and self.user:

            membership = Membership.objects.filter(
                workspace=project.workspace,
                user=self.user,
            ).first()

            is_owner = project.workspace.owner_id == self.user.id

            is_admin = (
                membership is not None
                and membership.role == "admin"
            )

            if not (is_owner or is_admin):
                self.add_error(
                    "project",
                    "Only workspace owners and admins can create or edit tasks."
                )

            if assigned_to:

                is_workspace_member = (
                    project.workspace.owner_id == assigned_to.id
                    or Membership.objects.filter(
                        workspace=project.workspace,
                        user=assigned_to
                    ).exists()
                )

                if not is_workspace_member:
                    self.add_error(
                        "assigned_to",
                        "You can only assign tasks to workspace members."
                    )

        return cleaned_data


class TaskCommentForm(forms.ModelForm):

    class Meta:
        model = Comment
        fields = ["content"]

        widgets = {
            "content": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Write your comment here...",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["content"].label = "Add a Comment"
        self.fields["content"].required = True
