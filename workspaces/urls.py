from django.urls import path
from . import views

urlpatterns = [
    path("", views.workspace_list, name="workspace_list"),
    path("create/", views.workspace_create, name="workspace_create"),

    path("<slug:slug>/", views.workspace_detail, name="workspace_detail"),

    path(
        "<slug:slug>/members/add/",
        views.add_workspace_member,
        name="add_workspace_member",
    ),
    path(
        "<slug:slug>/members/<int:membership_id>/remove/",
        views.remove_workspace_member,
        name="remove_workspace_member",
    ),
]