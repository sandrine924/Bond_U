from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .forms import RegisterForm, LoginForm, StaffLoginForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect("learning:dashboard" if not request.user.profile.is_staff_role
                        else "institution:analytics")
    form = LoginForm(request.POST or None)
    register_form = RegisterForm()
    error = None
    if request.method == "POST" and "login" in request.POST:
        if form.is_valid():
            user = authenticate(request,
                                username=form.cleaned_data["username"],
                                password=form.cleaned_data["password"])
            if user:
                login(request, user)
                return redirect("learning:dashboard" if not user.profile.is_staff_role
                                else "institution:analytics")
            error = "Wrong username or password."
    return render(request, "accounts/login.html", {
        "form": form, "register_form": register_form, "error": error,
    })


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("learning:dashboard")
        return render(request, "accounts/login.html", {
            "form": LoginForm(), "register_form": form, "error": None,
            "register_mode": True,
        })
    return redirect("accounts:login")


def staff_login_view(request):
    if request.user.is_authenticated and request.user.profile.is_staff_role:
        return redirect("institution:analytics")
    form = StaffLoginForm(request.POST or None)
    error = None
    if request.method == "POST" and form.is_valid():
        user = authenticate(request,
                            username=form.cleaned_data["username"],
                            password=form.cleaned_data["password"])
        if user and user.profile.is_staff_role:
            login(request, user)
            return redirect("institution:analytics")
        error = "Not a staff account."
    return render(request, "accounts/staff_login.html", {"form": form, "error": error})


def logout_view(request):
    logout(request)
    return redirect("pages:home")


@login_required
def profile_view(request):
    return render(request, "accounts/profile.html", {"profile": request.user.profile})