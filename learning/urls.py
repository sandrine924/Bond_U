from django.urls import path
from . import views

app_name = "learning"
urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("course/<slug:slug>/", views.course_overview, name="course"),
    path("course/<slug:slug>/lesson/<int:order>/", views.lesson, name="lesson"),
    path("course/<slug:slug>/lesson/<int:order>/done/", views.mark_done, name="mark_done"),
    path("course/<slug:slug>/exam/", views.exam, name="exam"),
    path("grades/", views.grades, name="grades"),
    path("certificates/", views.awards, name="awards"),
    path("certificates/<uuid:public_id>/", views.certificate, name="certificate"),
]