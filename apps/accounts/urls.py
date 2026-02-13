from django.urls import path
from .auth_views import AuthTokenObtainPairView, AuthTokenRefreshView
from .views import MasterDetailView, MasterListView, MeView, RegisterView

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/token/", AuthTokenObtainPairView.as_view(), name="token_obtain"),
    path("auth/token/refresh/", AuthTokenRefreshView.as_view(), name="token_refresh"),
    path("me/", MeView.as_view(), name="me"),
    path("masters/", MasterListView.as_view(), name="masters"),
    path("masters/<int:pk>/", MasterDetailView.as_view(), name="master-detail"),
]
