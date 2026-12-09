import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.urls import get_resolver
from django.urls.resolvers import URLPattern, URLResolver


def show_urls(patterns, prefix=''):
    for pattern in patterns:
        route = prefix + str(pattern.pattern)

        if isinstance(pattern, URLPattern):
            print(f'{route} -> {pattern.name or "-"}')

        elif isinstance(pattern, URLResolver):
            show_urls(pattern.url_patterns, route)


show_urls(get_resolver().url_patterns)
