from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()


class WorkspaceMemberForm(forms.Form):
    email = forms.EmailField(
        label="Member Email",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Enter registered user's email",
        }),
    )

    role = forms.ChoiceField(
        choices=[
            ("member", "Member"),
            ("admin", "Admin"),
        ],
        widget=forms.Select(attrs={
            "class": "form-select",
        }),
    )

    def __init__(self, *args, can_assign_admin=False, **kwargs):
        super().__init__(*args, **kwargs)

        if not can_assign_admin:
            self.fields["role"].choices = [("member", "Member")]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        user = User.objects.filter(email__iexact=email).first()

        if not user:
            raise forms.ValidationError(
                "No registered TaskFlow user found with this email."
            )

        self.user = user
        return email