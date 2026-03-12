from .models import Hospital


def global_context(request):
    """Add global context to all templates."""
    context = {
        'app_name': 'MedFlare',
        'app_tagline': 'Digital Healthcare & Hospitality',
    }
    if request.user.is_authenticated:
        context['user_role'] = request.user.get_role_display()
        context['hospitals'] = Hospital.objects.filter(is_active=True)
    return context
