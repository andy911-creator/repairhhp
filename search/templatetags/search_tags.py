from django import template

register = template.Library()


@register.inclusion_tag('partials/search_bar.html', takes_context=True)
def search_bar(context):
    """
    Renders the global search bar and preserves current query if present.
    """
    request = context.get('request')
    query = ''
    if request:
        query = request.GET.get('q', '').strip()
    return {'query': query}