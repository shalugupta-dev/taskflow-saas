
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render

from projects.models import Project
from tasks.models import Task, ActivityLog
from workspaces.models import Workspace


@login_required
def dashboard_view(request):

    # Workspaces accessible to logged-in user
    workspaces = Workspace.objects.filter(
        Q(owner=request.user) |
        Q(memberships__user=request.user)
    ).distinct()

    # Projects belonging to accessible workspaces
    projects = Project.objects.filter(
        workspace__in=workspaces
    ).select_related(
        "workspace",
        "created_by"
    )

    # Tasks belonging to accessible workspaces
    tasks = Task.objects.filter(
        project__workspace__in=workspaces
    ).select_related(
        "project",
        "assigned_to",
        "created_by"
    )

    # Project analytics
    total_projects = projects.count()

    active_projects = projects.filter(
        status="active"
    ).count()

    completed_projects = projects.filter(
        status="completed"
    ).count()

    # Other projects calculation
    other_projects = (
        total_projects
        - active_projects
        - completed_projects
    )

    # Task analytics
    total_tasks = tasks.count()

    pending_tasks = tasks.filter(
        status="todo"
    ).count()

    in_progress_tasks = tasks.filter(
        status="in_progress"
    ).count()

    review_tasks = tasks.filter(
        status="review"
    ).count()

    completed_tasks = tasks.filter(
        status="done"
    ).count()

    # Task completion percentage
    if total_tasks > 0:
        completion_percentage = round(
            (completed_tasks / total_tasks) * 100
        )
    else:
        completion_percentage = 0

    # Recent projects
    recent_projects = projects.order_by(
        "-created_at"
    )[:5]

    # Recent tasks
    recent_tasks = tasks.order_by(
        "-created_at"
    )[:5]

    # Recent activities
    recent_activities = ActivityLog.objects.filter(
        workspace__in=workspaces
    ).select_related(
        "user",
        "workspace"
    ).order_by("-created_at")[:5]

    context = {
        "user": request.user,

        # Workspace statistics
        "total_workspaces": workspaces.count(),

        # Project statistics
        "total_projects": total_projects,
        "active_projects": active_projects,
        "completed_projects": completed_projects,
        "other_projects": other_projects,

        # Task statistics
        "total_tasks": total_tasks,
        "pending_tasks": pending_tasks,
        "in_progress_tasks": in_progress_tasks,
        "review_tasks": review_tasks,
        "completed_tasks": completed_tasks,
        "completion_percentage": completion_percentage,

        # Recent records
        "recent_projects": recent_projects,
        "recent_tasks": recent_tasks,
        "recent_activities": recent_activities,
    }

    return render(
        request,
        "dashboard/index.html",
        context
    )


@login_required
def activity_list(request):

    # Workspaces accessible to logged-in user
    workspaces = Workspace.objects.filter(
        Q(owner=request.user) |
        Q(memberships__user=request.user)
    ).distinct()

    # Activities from accessible workspaces only
    activities = ActivityLog.objects.filter(
        workspace__in=workspaces
    ).select_related(
        "user",
        "workspace"
    ).order_by("-created_at")

    # Search
    search = request.GET.get(
        "search", ""
    ).strip()

    if search:
        activities = activities.filter(
            Q(action__icontains=search) |
            Q(user__username__icontains=search) |
            Q(user__full_name__icontains=search) |
            Q(workspace__name__icontains=search)
        )

    # Workspace filter
    selected_workspace = request.GET.get(
        "workspace", ""
    )

    if selected_workspace.isdigit():
        if workspaces.filter(
            pk=selected_workspace
        ).exists():

            activities = activities.filter(
                workspace_id=selected_workspace
            )
        else:
            selected_workspace = ""

    context = {
        "activities": activities,
        "workspaces": workspaces,
        "search_query": search,
        "selected_workspace": selected_workspace,
        "total_activities": activities.count(),
    }

    return render(
        request,
        "dashboard/activity_list.html",
        context
    )
