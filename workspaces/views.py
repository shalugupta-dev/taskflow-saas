from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from .forms import WorkspaceCreateForm
from .member_forms import WorkspaceMemberForm
from .models import Workspace, Membership


def get_workspace_role(workspace, user):
    if workspace.owner_id == user.id:
        return "owner"

    membership = Membership.objects.filter(
        workspace=workspace,
        user=user,
    ).first()

    return membership.role if membership else None


def can_manage_members(workspace, user):
    return get_workspace_role(workspace, user) in ["owner", "admin"]


@login_required
def workspace_list(request):
    workspaces = Workspace.objects.filter(
        Q(owner=request.user) |
        Q(memberships__user=request.user)
    ).distinct().select_related("owner")

    return render(request, "workspaces/workspace_list.html", {
        "workspaces": workspaces,
    })


@login_required
def workspace_create(request):
    if request.method == "POST":
        form = WorkspaceCreateForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                workspace = form.save(commit=False)
                workspace.owner = request.user

                base_slug = slugify(workspace.name) or "workspace"
                unique_slug = base_slug
                counter = 1

                while Workspace.objects.filter(slug=unique_slug).exists():
                    unique_slug = f"{base_slug}-{counter}"
                    counter += 1

                workspace.slug = unique_slug
                workspace.save()

                Membership.objects.create(
                    workspace=workspace,
                    user=request.user,
                    role="owner",
                )

            messages.success(
                request,
                "Your workspace has been created successfully!"
            )
            return redirect("workspace_detail", slug=workspace.slug)

    else:
        form = WorkspaceCreateForm()

    return render(request, "workspaces/workspace_form.html", {
        "form": form,
    })


@login_required
def workspace_detail(request, slug):
    workspace = get_object_or_404(
        Workspace.objects.select_related("owner"),
        slug=slug,
    )

    role = get_workspace_role(workspace, request.user)

    if role is None:
        messages.error(request, "You do not have access to this workspace.")
        return redirect("workspace_list")

    members = Membership.objects.filter(
        workspace=workspace
    ).select_related("user")

    member_form = None

    if role in ["owner", "admin"]:
        member_form = WorkspaceMemberForm(
            can_assign_admin=(role == "owner")
        )

    return render(request, "workspaces/workspace_detail.html", {
        "workspace": workspace,
        "members": members,
        "membership": Membership.objects.filter(
            workspace=workspace,
            user=request.user,
        ).first(),
        "is_owner": role == "owner",
        "user_role": role,
        "member_form": member_form,
    })


@login_required
@require_POST
def add_workspace_member(request, slug):
    workspace = get_object_or_404(Workspace, slug=slug)
    actor_role = get_workspace_role(workspace, request.user)

    if actor_role not in ["owner", "admin"]:
        messages.error(request, "You are not allowed to manage members.")
        return redirect("workspace_detail", slug=slug)

    form = WorkspaceMemberForm(
        request.POST,
        can_assign_admin=(actor_role == "owner"),
    )

    if form.is_valid():
        new_user = form.user
        selected_role = form.cleaned_data["role"]

        if Membership.objects.filter(
            workspace=workspace,
            user=new_user,
        ).exists():
            messages.warning(request, "This user is already a workspace member.")
        else:
            if actor_role == "admin":
                selected_role = "member"

            Membership.objects.create(
                workspace=workspace,
                user=new_user,
                role=selected_role,
            )

            messages.success(
                request,
                f"{new_user.username} has been added to the workspace."
            )
    else:
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)

    return redirect("workspace_detail", slug=slug)


@login_required
@require_POST
def remove_workspace_member(request, slug, membership_id):
    workspace = get_object_or_404(Workspace, slug=slug)
    actor_role = get_workspace_role(workspace, request.user)

    if actor_role not in ["owner", "admin"]:
        messages.error(request, "You are not allowed to remove members.")
        return redirect("workspace_detail", slug=slug)

    membership = get_object_or_404(
        Membership.objects.select_related("user"),
        id=membership_id,
        workspace=workspace,
    )

    if membership.user_id == workspace.owner_id:
        messages.error(request, "The workspace owner cannot be removed.")
        return redirect("workspace_detail", slug=slug)

    if actor_role == "admin" and membership.role != "member":
        messages.error(
            request,
            "Admins can remove regular members only."
        )
        return redirect("workspace_detail", slug=slug)

    username = membership.user.username
    membership.delete()

    messages.success(
        request,
        f"{username} has been removed from the workspace."
    )

    return redirect("workspace_detail", slug=slug)