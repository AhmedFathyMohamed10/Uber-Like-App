from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/tenants/", include("apps.tenants.urls")),
    path("api/auth/", include("apps.users.urls")),
    path("api/drivers/", include("apps.drivers.urls")),
    path("api/rides/", include("apps.rides.urls")),
    path("api/payments/", include("apps.payments.urls")),
    path("api/promotions/", include("apps.promotions.urls")),
    path("api/ratings/", include("apps.ratings.urls")),
    path("api/notifications/", include("apps.notifications.urls")),
    path("api/analytics/", include("apps.analytics.urls")),
    path("api/support/", include("apps.support.urls")),
]
