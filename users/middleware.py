from django.shortcuts import redirect
from django.urls import reverse

class NoBackMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # If user is logged out, block access to dashboard
        if not request.user.is_authenticated:
            if request.path in [reverse("dashboard")]:
                return redirect("login")  # homepage
        elif request.path is reverse("user_list"):
                return redirect("admin-login")
        return response


class NoCacheMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response["Pragma"] = "no-cache"
        response["Expires"] = "0"
        return response