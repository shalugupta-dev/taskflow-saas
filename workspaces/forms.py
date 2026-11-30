from django import forms
from .models import Workspace


class WorkspaceCreateForm(forms.ModelForm):
    class Meta:
        model = Workspace
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter workspace name",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Describe your workspace",
                "rows": 4,
            }),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError("Workspace name is required.")

        return name