# backend/core/urls.py
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.routers import DefaultRouter

from .views import (
    RegisterView,
    MeView,
    AttachmentUploadView,
    LoginCompatView,
    UserSearchView,
)
from .viewsets import TaskViewSet, GroupViewSet  # ✅ import the new GroupViewSet

# ---------------------
# Authentication routes
# ---------------------
urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginCompatView.as_view(), name="auth-login-compat"),
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
    path("users/search/", UserSearchView.as_view(), name="user-search"),
]

# ---------------------
# API Router
# ---------------------
router = DefaultRouter()
router.register(r"tasks", TaskViewSet, basename="task")
router.register(r"groups", GroupViewSet, basename="group")

urlpatterns += [
    path("", include(router.urls)),
    path("attachments/upload/", AttachmentUploadView.as_view(), name="attachments-upload"),
]
