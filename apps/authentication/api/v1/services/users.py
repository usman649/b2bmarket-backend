from apps.authentication.api.v1.repositories.users import UserRepository
from apps.authentication.api.v1.serializers.users import (
    UserLoginSerializer,
    UserMeSerializer,
    UserRegisterSerializer,
)
from apps.authentication.api.v1.services.user_manager import UserManager
from apps.authentication.api.v1.utils.otp import send_verification_email
from apps.authentication.models import User
from apps.core.exceptions import UserAlreadyExistsException
from apps.core.services import BaseService
from apps.product.utils import merge_session_to_db,merge_session_to_db_cart

class UserService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = UserRepository

    def me(self, *args, **kwargs):
        return self.get_response_object(
            obj=self.request.user,
            response_serializer_class=UserMeSerializer,
            context={"request": self.request},
        )

    def login(self, *args, **kwargs):
        serializer_class = UserLoginSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer_class.is_valid(raise_exception=True)

        user = serializer_class.validated_data.get("user")
        merge_session_to_db(user,request=self.request)
        merge_session_to_db_cart(user,request=self.request)
        token = UserManager.get_tokens_for_user(user)

        return self.get_response_object(
            obj={
                "result": token,
            },
            context={"request": self.request},
        )

    def register(self, *args, **kwargs):
        serializer = UserRegisterSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data.get("email")

        if User.objects.filter(email=email, is_verified=True).exists():
            raise UserAlreadyExistsException()

        if not User.objects.filter(email=email, is_verified=False).exists():
            serializer.save()

        send_verification_email(email)

        return self.get_response_object(
            obj={"result": "OTP code was sent to the user"},
            context={"request": self.request},
        )
