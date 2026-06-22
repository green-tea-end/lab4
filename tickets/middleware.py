from .models import AuditLog
import uuid

class RequestIDMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.request_id = request.headers.get('X-Request-ID', str(uuid.uuid4()))
        response = self.get_response(request)
        response['X-Request-ID'] = request.request_id
        return response

class CorporatePortalMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.user.is_authenticated and not request.path.startswith('/admin/'):
            AuditLog.objects.create(
                user=request.user,
                ip_address=request.META.get('REMOTE_ADDR'),
                path=request.path,
                method=request.method,
                result_status=response.status_code
            )
        return response