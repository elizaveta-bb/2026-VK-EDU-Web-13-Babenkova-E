from django.core.cache import cache

from .sidebar import BEST_MEMBERS_KEY, POPULAR_TAGS_KEY, best_members_from_db, popular_tags_from_db


def sidebar(request):
    return {
        "popular_tags": cache.get_or_set(POPULAR_TAGS_KEY, popular_tags_from_db),
        "best_members": cache.get_or_set(BEST_MEMBERS_KEY, best_members_from_db),
    }
