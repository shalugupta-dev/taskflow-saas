from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Project
from .forms import ProjectForm
from workspaces.models import Membership


def get_workspace_role(workspace, user):
    if workspace.owner_id == user.id:
        return "owner"

    membership = Membership.objects.filter(
        workspace=workspace,
        user=user,
    ).first()

    return membership.role if membership else None


@login_required
def project_list(request):
    projects = Project.objects.filter(
        workspace__in=(
            Membership.objects.filter(
                user=request.user
            ).values("workspace_id")
        )
    ) | Project.objects.filter(
        workspace__owner=request.user
    )

    projects = projects.distinct().select_related(
        "workspace", "created_by"
    )

    return render(request, "projects/project_list.html", {
        "projects": projects,
    })


@login_required
def project_create(request):
    if request.method == "POST":
        form = ProjectForm(request.POST, user=request.user)

        if form.is_valid():
            project = form.save(commit=False)
            project.created_by = request.user
            project.save()

            messages.success(
                request,
                "Project created successfully!"
            )

            return redirect("project_detail", pk=project.pk)

    else:
        form = ProjectForm(user=request.user)

    return render(request, "projects/project_form.html", {
        "form": form,
        "page_title": "Create Project",
    })


@login_required
def project_detail(request, pk):
    project = get_object_or_404(
        Project.objects.select_related("workspace", "created_by"),
        pk=pk,
    )

    role = get_workspace_role(project.workspace, request.user)

    if role is None:
        messages.error(request, "You do not have access to this project.")
        return redirect("project_list")

    can_manage = role in ["owner", "admin"]

    return render(request, "projects/project_detail.html", {
        "project": project,
        "user_role": role,
        "can_manage": can_manage,
    })


@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk)

    role = get_workspace_role(project.workspace, request.user)

    if role not in ["owner", "admin"]:
        messages.error(request, "You are not allowed to edit this project.")
        return redirect("project_detail", pk=project.pk)

    if request.method == "POST":
        form = ProjectForm(
            request.POST,
            instance=project,
            user=request.user,
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Project updated successfully!")
            return redirect("project_detail", pk=project.pk)

    else:
        form = ProjectForm(instance=project, user=request.user)

    return render(request, "projects/project_form.html", {
        "form": form,
        "page_title": "Edit Project",
    })


@login_required
@require_POST
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)

    role = get_workspace_role(project.workspace, request.user)

    if role not in ["owner", "admin"]:
        messages.error(request, "You are not allowed to delete this project.")
        return redirect("project_detail", pk=project.pk)

    project.delete()

    messages.success(request, "Project deleted successfully!")
    return redirect("project_list")