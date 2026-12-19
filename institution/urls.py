from django.urls import path
from . import views

app_name = "institution"
urlpatterns = [
    path("analytics/", views.analytics, name="analytics"),
    path("cms/", views.cms, name="cms"),
    path("cms/<slug:slug>/toggle/", views.cms_toggle, name="cms_toggle"),
    path("users/", views.users, name="users"),
    path("users/<int:user_id>/flag/", views.flag_toggle, name="flag_toggle"),
]