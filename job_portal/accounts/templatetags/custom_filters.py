from django import template

register = template.Library()

@register.filter(name='split_comma')
def split_comma(value, arg=None):
    """Split a comma-separated string into a list. Optionally limit items."""
    if not value:
        return []
    
    # Handle both string and list values gracefully
    if isinstance(value, str):
        items = [item.strip() for item in value.split(',') if item.strip()]
    elif isinstance(value, (list, tuple)):
        items = list(value)
    else:
        items = [str(value).strip()] if value else []

    if arg:
        try:
            return items[:int(arg)]
        except (ValueError, TypeError):
            pass
    return items
