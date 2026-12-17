from django.urls import path
from . import views

app_name = "pages"
urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("how-it-works/", views.how_it_works, name="how"),
    path("resources/", views.resources, name="resources"),
    path("contact/", views.contact, name="contact"),
    path("referral/", views.referral, name="referral"),
]