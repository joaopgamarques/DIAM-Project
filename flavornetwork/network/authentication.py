from rest_framework.authentication import SessionAuthentication


class CsrfExemptSessionAuthentication(SessionAuthentication):
    """
    SessionAuthentication subclass that skips DRF's CSRF enforcement.

    This is safe for our use case because:
    - CORS restricts which origins can make requests (localhost:3000 only)
    - IsAuthenticated ensures a valid session exists
    - Regular Django views still use standard CSRF protection via middleware
    - Only DRF API views (called from the React SPA) use this class
    """

    def enforce_csrf(self, request):
        return  # Skip CSRF check for API views
