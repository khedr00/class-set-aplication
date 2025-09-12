# from rest_framework_simplejwt.authentication import JWTAuthentication
# from .models import Hall
# from rest_framework.exceptions import AuthenticationFailed
# from jwt import decode as jwt_decode
# from django.conf import settings

# class HallJWTAuthentication(JWTAuthentication):
#     def get_user(self, validated_token):
#         hall_id = validated_token.get('hall_id')
#         if hall_id is None:
#             raise AuthenticationFailed("invalid token")

#         try:
#             return Hall.objects.get(id=hall_id)
#         except Hall.DoesNotExist:
#             raise AuthenticationFailed("Hall not found ")
# core/authentication.py
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.contrib.auth import get_user_model
from rest_framework.exceptions import AuthenticationFailed
from core.models import Hall

User = get_user_model()

class CustomJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        user_id = validated_token.get('user_id')
        hall_id = validated_token.get('hall_id')

        if user_id:
            try:
                return User.objects.get(id=user_id)
            except User.DoesNotExist:
                raise AuthenticationFailed("User not found")

        elif hall_id:
            try:
                return Hall.objects.get(id=hall_id)
            except Hall.DoesNotExist:
                raise AuthenticationFailed("Hall not found")

        raise AuthenticationFailed("Token has no recognizable user or hall ID")
