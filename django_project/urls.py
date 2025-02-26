from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static

# Import views
from accounts.views import dashboard, user_group_tests
from group_tests.views import (
    group_test_create,
    group_test_detail,
    group_test_update,
    group_test_delete,
    upcoming_group_tests,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    
    path('dashboard/', dashboard, name='dashboard'),
    path('grouptests/', user_group_tests, name='user_group_tests'),

    path("", include("pages.urls")),

    path("ngos/", include("ngos.urls")),

    path('grouptests/create/', group_test_create, name='group_test_create'),
    path('grouptests/<int:id>/', group_test_detail, name='group_test_detail'),
    path('grouptests/<int:id>/update/', group_test_update, name='group_test_update'),
    path('grouptests/<int:id>/delete/', group_test_delete, name='group_test_delete'),
    path('grouptests/upcoming/', upcoming_group_tests, name='upcoming_group_tests'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    import debug_toolbar

    urlpatterns = [
        path("__debug__/", include(debug_toolbar.urls)),
    ] + urlpatterns
