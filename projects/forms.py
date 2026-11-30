
from django import forms
from django.db.models import Q

from .models import Project
from workspaces.models import Workspace, Membership


class ProjectForm(forms.ModelForm):

    class Meta:
        model = Project

        fields = [
            "workspace",
            "name",
            "description",
            "status",
            "priority",
            "start_date",
            "due_date",
        ]

        widgets = {
            "workspace": forms.Select(attrs={
                "class": "form-select",
            }),
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter project name",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Describe your project",
            }),
            "status": forms.Select(attrs={
                "class": "form-select",
            }),
            "priority": forms.Select(attrs={
                "class": "form-select",
            }),
            "start_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date",
            }),
            "due_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date",
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.user = user

        if user is not None:
            manageable_workspaces = Workspace.objects.filter(
                Q(owner=user) |
                Q(
                    memberships__user=user,
                    memberships__role__in=["owner", "admin"]
                )
            ).distinct()

            self.fields["workspace"].queryset = manageable_workspaces

    def clean(self):
        cleaned_data = super().clean()

        start_date = cleaned_data.get("start_date")
        due_date = cleaned_data.get("due_date")

        if start_date and due_date and due_date < start_date:
            self.add_error(
                "due_date",
                "Due date cannot be earlier than the start date."
            )

        workspace = cleaned_data.get("workspace")

        if workspace and self.user:
            membership = Membership.objects.filter(
                workspace=workspace,
                user=self.user,
            ).first()

            is_owner = workspace.owner_id == self.user.id

            if not is_owner and membership is None:
                self.add_error(
                    "workspace",
                    "You do not have access to this workspace."
                )

            elif not is_owner and membership.role not in ["owner", "admin"]:
                self.add_error(
                    "workspace",
                    "Only workspace owners and admins can create or edit projects."
                )

        return cleaned_data
