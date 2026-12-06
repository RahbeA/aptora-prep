import traceback

from .models import ErrorEvent


class ErrorCaptureMiddleware:
    """Records unhandled exceptions and 5xx API responses for the System health panel."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code >= 500 and response.status_code != 503 and request.path.startswith("/api/"):
            try:
                ErrorEvent.objects.create(kind="server", path=request.path[:300], message=f"HTTP {response.status_code}")
            except Exception:
                pass
        return response

    def process_exception(self, request, exception):
        try:
            ErrorEvent.objects.create(kind="server", path=request.path[:300],
                                      message="".join(traceback.format_exception_only(type(exception), exception))[:2000])
        except Exception:
            pass
