
from django.urls import path
from . import views

urlpatterns = [
    # Task URLs
    path("", views.task_list, name="task_list"),
    path("create/", views.task_create, name="task_create"),
    path("<int:pk>/", views.task_detail, name="task_detail"),
    path("<int:pk>/edit/", views.task_edit, name="task_edit"),
    path("<int:pk>/delete/", views.task_delete, name="task_delete"),

    # Comment URL
    path(
        "<int:pk>/comments/<int:comment_id>/delete/",
        views.comment_delete,
        name="comment_delete",
    ),

    # Notification URLs
    path("notifications/", views.notification_list, name="notification_list"),
    path(
        "notifications/<int:pk>/read/",
        views.notification_mark_read,
        name="notification_mark_read",
    ),
    path(
        "notifications/mark-all-read/",
        views.notification_mark_all_read,
        name="notification_mark_all_read",
    ),

    # Kanban Board URLs
    path("kanban/", views.kanban_board, name="kanban_board"),
    path(
        "kanban/<int:pk>/update-status/",
        views.kanban_update_status,
        name="kanban_update_status",
    ),
    path(
        "kanban/<int:pk>/drag-update/",
        views.kanban_drag_update,
        name="kanban_drag_update",
    ),
]
