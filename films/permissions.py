from rest_framework.permissions import BasePermission
from datetime import datetime, timedelta

class TotpRequires(BasePermission):
    message = "Необходимо пройти двухфакторную аутентификацию"
    def has_permission(self, request, view):
        totp_timeout = request.session.get('totp_timeout')
        if totp_timeout and totp_timeout < datetime.now():
            return False
        return bool(request.user and request.session.get('totp_activated', False))