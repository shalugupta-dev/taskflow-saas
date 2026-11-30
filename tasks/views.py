
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Task, Comment, ActivityLog, Notification
from .forms import TaskForm, TaskCommentForm
from workspaces.models import Membership


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def accessible_tasks(user):
    """Return tasks belonging to the user's workspaces."""

    return Task.objects.filter(
        Q(project__workspace__owner=user) |
        Q(project__workspace__memberships__user=user)
    ).distinct()


def get_workspace_role(workspace, user):
    """Get user's role in a workspace."""

    if workspace.owner_id == user.id:
        return "owner"

    membership = Membership.objects.filter(
        workspace=workspace,
        user=user,
    ).first()

    return membership.role if membership else None


def can_manage_task(task, user):
    """Only owners and admins can manage tasks."""

    role = get_workspace_role(
        task.project.workspace,
        user
    )

    return role in ["owner", "admin"]


def can_update_task_status(task, user):
    """Members can update only their assigned tasks."""

    return (
        can_manage_task(task, user)
        or task.assigned_to_id == user.id
    )


def create_task_notification(user, message):
    """Create a notification for a user."""

    if user:
        Notification.objects.create(
            user=user,
            message=message
        )


# ==========================================
# TASK LIST
# ==========================================

@login_required
def task_list(request):

    tasks = accessible_tasks(request.user).select_related(
        "project",
        "project__workspace",
        "assigned_to",
        "created_by",
    )

    status = request.GET.get("status")
    priority = request.GET.get("priority")
    search = request.GET.get("search")

    if status:
        tasks = tasks.filter(status=status)

    if priority:
        tasks = tasks.filter(priority=priority)

    if search:
        tasks = tasks.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search)
        )

    context = {
        "tasks": tasks,
        "status_choices": Task.STATUS_CHOICES,
        "priority_choices": Task.PRIORITY_CHOICES,
        "selected_status": status or "",
        "selected_priority": priority or "",
        "search_query": search or "",
    }

    return render(
        request,
        "tasks/task_list.html",
        context
    )


# ==========================================
# TASK CREATE
# ==========================================

@login_required
def task_create(request):

    # Show only workspaces where user is owner or admin.
    manageable_workspaces = (
        request.user.owned_workspaces.exists()
        or Membership.objects.filter(
            user=request.user,
            role="admin"
        ).exists()
    )

    if not manageable_workspaces:

        messages.error(
            request,
            "Only workspace owners and admins can create tasks."
        )

        return redirect("task_list")

    if request.method == "POST":

        form = TaskForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():

            task = form.save(commit=False)

            # Verify permission for the selected workspace.
            role = get_workspace_role(
                task.project.workspace,
                request.user
            )

            if role not in ["owner", "admin"]:

                messages.error(
                    request,
                    "You cannot create tasks in this workspace."
                )

                return redirect("task_list")

            task.created_by = request.user
            task.save()

            if (
                task.assigned_to
                and task.assigned_to_id != request.user.id
            ):
                create_task_notification(
                    task.assigned_to,
                    f"You have been assigned a new task: {task.title}"
                )

            ActivityLog.objects.create(
                workspace=task.project.workspace,
                user=request.user,
                action=f"Created task: {task.title}",
            )

            messages.success(
                request,
                "Task created successfully!"
            )

            return redirect(
                "task_detail",
                pk=task.pk
            )

    else:

        form = TaskForm(
            user=request.user
        )

    return render(
        request,
        "tasks/task_form.html",
        {
            "form": form,
            "page_title": "Create Task",
        }
    )


# ==========================================
# TASK DETAIL AND COMMENTS
# ==========================================

@login_required
def task_detail(request, pk):

    task = get_object_or_404(
        accessible_tasks(request.user).select_related(
            "project",
            "project__workspace",
            "assigned_to",
            "created_by",
        ),
        pk=pk,
    )

    can_manage = can_manage_task(
        task,
        request.user
    )

    role = get_workspace_role(
        task.project.workspace,
        request.user
    )

    can_moderate_comments = role in ["owner", "admin"]

    if request.method == "POST":

        comment_form = TaskCommentForm(request.POST)

        if comment_form.is_valid():

            comment = comment_form.save(commit=False)
            comment.task = task
            comment.user = request.user
            comment.save()

            if (
                task.created_by
                and task.created_by_id != request.user.id
            ):
                create_task_notification(
                    task.created_by,
                    f"{request.user.username} commented on your task: {task.title}"
                )

            if (
                task.assigned_to
                and task.assigned_to_id != request.user.id
                and task.assigned_to_id != task.created_by_id
            ):
                create_task_notification(
                    task.assigned_to,
                    f"{request.user.username} commented on task: {task.title}"
                )

            ActivityLog.objects.create(
                workspace=task.project.workspace,
                user=request.user,
                action=f"Commented on task: {task.title}",
            )

            messages.success(
                request,
                "Comment added successfully!"
            )

            return redirect(
                "task_detail",
                pk=task.pk
            )

    else:

        comment_form = TaskCommentForm()

    comments = task.comments.select_related(
        "user"
    ).all()

    return render(
        request,
        "tasks/task_detail.html",
        {
            "task": task,
            "can_manage": can_manage,
            "can_moderate_comments": can_moderate_comments,
            "comment_form": comment_form,
            "comments": comments,
        }
    )


# ==========================================
# TASK EDIT
# ==========================================

@login_required
def task_edit(request, pk):

    task = get_object_or_404(
        accessible_tasks(request.user).select_related(
            "project__workspace",
            "assigned_to",
        ),
        pk=pk,
    )

    if not can_manage_task(task, request.user):

        messages.error(
            request,
            "Only workspace owners and admins can edit tasks."
        )

        return redirect(
            "task_detail",
            pk=task.pk
        )

    if request.method == "POST":

        old_assignee_id = task.assigned_to_id

        form = TaskForm(
            request.POST,
            instance=task,
            user=request.user,
        )

        if form.is_valid():

            updated_task = form.save()

            if (
                updated_task.assigned_to
                and updated_task.assigned_to_id != old_assignee_id
                and updated_task.assigned_to_id != request.user.id
            ):
                create_task_notification(
                    updated_task.assigned_to,
                    f"You have been assigned a task: {updated_task.title}"
                )

            ActivityLog.objects.create(
                workspace=updated_task.project.workspace,
                user=request.user,
                action=f"Updated task: {updated_task.title}",
            )

            messages.success(
                request,
                "Task updated successfully!"
            )

            return redirect(
                "task_detail",
                pk=task.pk
            )

    else:

        form = TaskForm(
            instance=task,
            user=request.user
        )

    return render(
        request,
        "tasks/task_form.html",
        {
            "form": form,
            "page_title": "Edit Task",
        }
    )


# ==========================================
# TASK DELETE
# ==========================================

@login_required
@require_POST
def task_delete(request, pk):

    task = get_object_or_404(
        accessible_tasks(request.user).select_related(
            "project__workspace"
        ),
        pk=pk,
    )

    if not can_manage_task(task, request.user):

        messages.error(
            request,
            "Only workspace owners and admins can delete tasks."
        )

        return redirect(
            "task_detail",
            pk=task.pk
        )

    workspace = task.project.workspace
    task_title = task.title

    ActivityLog.objects.create(
        workspace=workspace,
        user=request.user,
        action=f"Deleted task: {task_title}",
    )

    task.delete()

    messages.success(
        request,
        "Task deleted successfully!"
    )

    return redirect("task_list")


# ==========================================
# COMMENT DELETE
# ==========================================

@login_required
@require_POST
def comment_delete(request, pk, comment_id):

    task = get_object_or_404(
        accessible_tasks(request.user).select_related(
            "project__workspace"
        ),
        pk=pk,
    )

    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        task=task,
    )

    role = get_workspace_role(
        task.project.workspace,
        request.user
    )

    can_delete = (
        comment.user_id == request.user.id
        or role in ["owner", "admin"]
    )

    if not can_delete:

        messages.error(
            request,
            "You are not allowed to delete this comment."
        )

        return redirect(
            "task_detail",
            pk=task.pk
        )

    comment.delete()

    ActivityLog.objects.create(
        workspace=task.project.workspace,
        user=request.user,
        action=f"Deleted a comment on task: {task.title}",
    )

    messages.success(
        request,
        "Comment deleted successfully!"
    )

    return redirect(
        "task_detail",
        pk=task.pk
    )


# ==========================================
# NOTIFICATION VIEWS
# ==========================================

@login_required
def notification_list(request):

    notifications = request.user.notifications.all()

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return render(
        request,
        "tasks/notification_list.html",
        {
            "notifications": notifications,
            "unread_count": unread_count,
        }
    )


@login_required
@require_POST
def notification_mark_read(request, pk):

    notification = get_object_or_404(
        request.user.notifications,
        pk=pk
    )

    notification.is_read = True

    notification.save(
        update_fields=["is_read"]
    )

    messages.success(
        request,
        "Notification marked as read."
    )

    return redirect("notification_list")


@login_required
@require_POST
def notification_mark_all_read(request):

    request.user.notifications.filter(
        is_read=False
    ).update(is_read=True)

    messages.success(
        request,
        "All notifications marked as read."
    )

    return redirect("notification_list")


# ==========================================
# KANBAN BOARD
# ==========================================

@login_required
def kanban_board(request):

    tasks = accessible_tasks(
        request.user
    ).select_related(
        "project",
        "project__workspace",
        "assigned_to",
        "created_by",
    )

    status_columns = [
        ("todo", "To Do"),
        ("in_progress", "In Progress"),
        ("review", "In Review"),
        ("done", "Done"),
    ]

    board_columns = []

    for status, label in status_columns:

        column_tasks = tasks.filter(
            status=status
        )

        board_columns.append({
            "status": status,
            "label": label,
            "tasks": column_tasks,
            "count": column_tasks.count(),
        })

    context = {
        "board_columns": board_columns,
    }

    return render(
        request,
        "tasks/kanban_board.html",
        context
    )


# ==========================================
# KANBAN TASK STATUS UPDATE
# ==========================================

@login_required
@require_POST
def kanban_update_status(request, pk):

    task = get_object_or_404(
        accessible_tasks(request.user).select_related(
            "project__workspace",
            "assigned_to",
        ),
        pk=pk,
    )

    if not can_update_task_status(task, request.user):

        messages.error(
            request,
            "You are not allowed to update this task."
        )

        return redirect("kanban_board")

    new_status = request.POST.get("status")

    valid_statuses = [
        choice[0]
        for choice in Task.STATUS_CHOICES
    ]

    if new_status not in valid_statuses:

        messages.error(
            request,
            "Invalid task status."
        )

        return redirect("kanban_board")

    old_status = task.get_status_display()

    if task.status == new_status:

        messages.info(
            request,
            "Task is already in this status."
        )

        return redirect("kanban_board")

    task.status = new_status

    task.save(
        update_fields=["status", "updated_at"]
    )

    ActivityLog.objects.create(
        workspace=task.project.workspace,
        user=request.user,
        action=(
            f"Changed task '{task.title}' "
            f"from {old_status} "
            f"to {task.get_status_display()}"
        ),
    )

    messages.success(
        request,
        f"Task status updated to {task.get_status_display()}."
    )

    return redirect("kanban_board")


# ==========================================
# KANBAN DRAG AND DROP API
# ==========================================

@login_required
@require_POST
def kanban_drag_update(request, pk):

    task = get_object_or_404(
        accessible_tasks(request.user).select_related(
            "project__workspace",
            "assigned_to",
        ),
        pk=pk,
    )

    if not can_update_task_status(task, request.user):

        return JsonResponse({
            "success": False,
            "message": "You are not allowed to update this task."
        }, status=403)

    new_status = request.POST.get("status")

    valid_statuses = [
        choice[0]
        for choice in Task.STATUS_CHOICES
    ]

    if new_status not in valid_statuses:

        return JsonResponse({
            "success": False,
            "message": "Invalid task status."
        }, status=400)

    old_status = task.get_status_display()

    if task.status == new_status:

        return JsonResponse({
            "success": True,
            "message": "Task status unchanged.",
            "status": new_status,
        })

    task.status = new_status

    task.save(
        update_fields=["status", "updated_at"]
    )

    ActivityLog.objects.create(
        workspace=task.project.workspace,
        user=request.user,
        action=(
            f"Moved task '{task.title}' "
            f"from {old_status} "
            f"to {task.get_status_display()}"
        ),
    )

    return JsonResponse({
        "success": True,
        "message": "Task moved successfully.",
        "status": new_status,
        "status_label": task.get_status_display(),
    })
