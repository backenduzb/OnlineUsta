from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


class AuthTokenObtainPairView(TokenObtainPairView):
    throttle_scope = "auth"


class AuthTokenRefreshView(TokenRefreshView):
    throttle_scope = "auth"
