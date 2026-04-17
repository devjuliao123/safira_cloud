from django.contrib.auth.backends import BaseBackend
from django.contrib.auth import get_user_model
from django.db import connections

User = get_user_model()

class SafiraPostgresBackend(BaseBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None

        # Authenticate against public.tbl_usuarios in PostgreSQL
        with connections['default'].cursor() as cursor:
            # Note: The user requested "senha: safira", so we check plain text as stored.
            # In a production system with hashed passwords, we would use check_password or similar.
            cursor.execute("SELECT email FROM public.tbl_usuarios WHERE email = %s AND senha = %s", [username, password])
            row = cursor.fetchone()

        if row:
            email = row[0]
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                # Create a shadow user in Django's auth system
                user = User.objects.create_user(username=email, email=email)
            return user
        return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
