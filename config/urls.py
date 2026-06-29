from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/login", include("authentication.urls")),
    path("api/sales/", include("sales.urls")),
    path(
        "api/admin/",
        include("admin_portal.urls")
    ),
]
