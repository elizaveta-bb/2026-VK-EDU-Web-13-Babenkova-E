import re

from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector


SEARCH_CONFIG = "russian"
MIN_SEARCH_LENGTH = 2
MAX_SEARCH_LENGTH = 100


def question_search_vector():
    return (
        SearchVector("title", config=SEARCH_CONFIG, weight="A")
        + SearchVector("text", config=SEARCH_CONFIG, weight="B")
    )


def search_questions(questions, text, *, prefix=False):
    if not MIN_SEARCH_LENGTH <= len(text) <= MAX_SEARCH_LENGTH:
        return questions.none()

    if prefix:
        words = re.findall(r"[^\W_]+", text)
        if not words:
            return questions.none()
        words[-1] += ":*"
        query = SearchQuery(" & ".join(words), config=SEARCH_CONFIG, search_type="raw")
    else:
        query = SearchQuery(text, config=SEARCH_CONFIG)

    vector = question_search_vector()
    return (
        questions.alias(search_document=vector)
        .filter(search_document=query)
        .annotate(relevance=SearchRank(vector, query))
        .order_by("-relevance", "-created_at", "-pk")
    )
