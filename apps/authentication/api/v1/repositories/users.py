from apps.authentication.models import User
from apps.core.exceptions import ObjectNotFoundException


class UserRepository:
    def get_users(self):
        users = User.objects.all()
        if not users:
            return []
        return users

    def get_user(self, user_id):
        user = User.objects.filter(id=user_id).first()
        if not user:
            raise ObjectNotFoundException()
        return user
