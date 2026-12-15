from django.urls import path
from . import views
app_name = "institution"
urlpatterns = [
    path("analytics/", views.analytics_stub, name="analytics"),
]