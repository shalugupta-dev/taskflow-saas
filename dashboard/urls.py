
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),

    path(
        "activity/",
        views.activity_list,
        name="activity_list"
    ),
]
