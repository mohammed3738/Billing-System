from django.templatetags.static import static


def site_branding(request):
    """Exposes the uploaded site logo (light/dark variants), falling back to the bundled default."""
    try:
        from superadmin.models import SiteSettings
        obj = SiteSettings.objects.first()
    except Exception:
        obj = None

    default_logo = static('images/taxporium-logo.jpeg')
    logo_light = obj.logo_light.url if obj and obj.logo_light else default_logo
    logo_dark = obj.logo_dark.url if obj and obj.logo_dark else default_logo

    return {
        'site_logo_light': logo_light,
        'site_logo_dark': logo_dark,
    }
