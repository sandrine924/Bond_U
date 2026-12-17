from django.urls import path
from django.shortcuts import render

app_name = "assistant"
def _stub(request):
    return render(request, "pages/home.html")   # temporary

urlpatterns = [path("", _stub, name="chat")]