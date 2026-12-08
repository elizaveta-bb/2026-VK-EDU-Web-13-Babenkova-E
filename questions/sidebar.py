from datetime import timedelta

from dateutil.relativedelta import relativedelta
from django.contrib.auth import get_user_model
from django.db.models import Count, Max, OuterRef, Q, Subquery, Sum
from django.db.models.functions import Coalesce
from django.urls import reverse
from django.utils import timezone

from .models import Answer, AnswerLike, Question, QuestionLike, Tag


POPULAR_TAGS_KEY = "questions:sidebar:popular-tags:v1"
BEST_MEMBERS_KEY = "questions:sidebar:best-members:v1"


def popular_tags_from_db():
    cutoff = timezone.now() - relativedelta(months=3)
    tags = (
        Tag.objects.annotate(
            count=Count("questions", filter=Q(questions__created_at__gte=cutoff)),
        )
        .filter(count__gt=0)
        .order_by("-count", "name", "pk")
        .values("name", "slug")[:10]
    )
    return [
        {"name": tag["name"], "url": reverse("questions:tag", args=[tag["slug"]])}
        for tag in tags
    ]


def top_authors(content_model, vote_model, content_field, cutoff):
    votes = (
        vote_model.objects.filter(**{content_field: OuterRef("pk")})
        .order_by()
        .values(content_field)
        .annotate(total=Sum("value"))
        .values("total")
    )
    return (
        content_model.objects.filter(created_at__gte=cutoff)
        .values("author_id")
        .annotate(score=Max(Coalesce(Subquery(votes), 0)))
        .order_by("-score", "author_id")
        .values_list("author_id", "score")[:10]
    )


def best_members_from_db():
    cutoff = timezone.now() - timedelta(days=7)
    scores = dict(top_authors(Question, QuestionLike, "question_id", cutoff))
    for user_id, score in top_authors(Answer, AnswerLike, "answer_id", cutoff):
        scores[user_id] = max(score, scores.get(user_id, score))

    top_ids = sorted(scores, key=lambda user_id: (-scores[user_id], user_id))[:10]
    users = get_user_model().objects.select_related("profile").in_bulk(top_ids)
    return [
        {"name": getattr(getattr(users[user_id], "profile", None), "display_name", "")
                 or users[user_id].get_full_name() or users[user_id].get_username()}
        for user_id in top_ids if user_id in users
    ]
