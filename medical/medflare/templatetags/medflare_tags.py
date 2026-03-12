from django import template

register = template.Library()


@register.filter
def aadhar_format(value):
    """Format Aadhar number: XXXX-XXXX-XXXX"""
    if value and len(str(value)) == 12:
        v = str(value)
        return f"{v[:4]}-{v[4:8]}-{v[8:]}"
    return value


@register.filter
def currency(value):
    """Format as Indian currency."""
    try:
        return f"₹{float(value):,.2f}"
    except (ValueError, TypeError):
        return value


@register.filter
def status_badge(status):
    """Return CSS class for status."""
    status_map = {
        'booked': 'badge-warning',
        'confirmed': 'badge-info',
        'in_progress': 'badge-primary',
        'completed': 'badge-success',
        'cancelled': 'badge-danger',
        'no_show': 'badge-secondary',
    }
    return status_map.get(status, 'badge-secondary')


@register.filter
def timing_icon(timing):
    """Return icon for medicine timing."""
    icons = {
        'morning': '🌅',
        'afternoon': '☀️',
        'night': '🌙',
        'morning_afternoon': '🌅☀️',
        'morning_night': '🌅🌙',
        'afternoon_night': '☀️🌙',
        'morning_afternoon_night': '🌅☀️🌙',
    }
    return icons.get(timing, '')
