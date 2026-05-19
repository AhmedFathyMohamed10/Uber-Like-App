from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from .serializers import (
    RegisterSerializer, VerifyOtpSerializer, LoginSerializer,
    UserSerializer, ChangePasswordSerializer, ForgotPasswordSerializer,
)
from .services import (
    register_user, verify_otp, login_user, change_password, forgot_password,
)


class AuthViewSet(GenericViewSet):
    queryset = None
    serializer_class = None

    def get_serializer_class(self):
        return {
            "register": RegisterSerializer,
            "verify_otp": VerifyOtpSerializer,
            "login": LoginSerializer,
            "me": UserSerializer,
            "change_password": ChangePasswordSerializer,
            "forgot_password": ForgotPasswordSerializer,
        }.get(self.action, UserSerializer)

    def get_permissions(self):
        if self.action in ("register", "verify_otp", "login", "forgot_password"):
            return [AllowAny()]
        return [IsAuthenticated()]

    @action(detail=False, methods=["post"])
    def register(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = register_user(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
            full_name=serializer.validated_data["full_name"],
            phone_number=serializer.validated_data.get("phone_number", ""),
            role=serializer.validated_data.get("role", "RIDER"),
        )
        return Response(
            {"user_id": str(user.id), "message": "OTP sent to email"},
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["post"])
    def verify_otp(self, request):
        serializer = VerifyOtpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user, error = verify_otp(
            serializer.validated_data["email"],
            serializer.validated_data["otp_code"],
        )
        if error:
            return Response({"error": error}, status=status.HTTP_400_BAD_REQUEST)
        tokens = get_tokens_for_user(user)
        return Response({
            "user": UserSerializer(user).data,
            "access": tokens["access"],
            "refresh": tokens["refresh"],
        })

    @action(detail=False, methods=["post"])
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user, access, refresh = login_user(
            serializer.validated_data["email"],
            serializer.validated_data["password"],
        )
        if not user:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({
            "user": UserSerializer(user).data,
            "access": access,
            "refresh": refresh,
        })

    @action(detail=False, methods=["get", "patch"])
    def me(self, request):
        if request.method == "GET":
            return Response(UserSerializer(request.user).data)
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=False, methods=["post"])
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        success, error = change_password(
            request.user,
            serializer.validated_data["old_password"],
            serializer.validated_data["new_password"],
        )
        if not success:
            return Response({"error": error}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"message": "Password changed"})

    @action(detail=False, methods=["post"])
    def forgot_password(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        forgot_password(serializer.validated_data["email"])
        return Response({"message": "OTP sent if email exists"})

    @action(detail=False, methods=["post"])
    def logout(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
        except Exception:
            pass
        return Response({"message": "Logged out"})


def get_tokens_for_user(user):
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user)
    return {"refresh": str(refresh), "access": str(refresh.access_token)}


class CustomTokenRefreshView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            return Response(response.data)
        return response
