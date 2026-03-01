from django.conf import settings


def global_settings(request):
    """Expose selected settings to all templates."""
    return {
        'MESSAGE_APP_URL': settings.MESSAGE_APP_URL,
    }
