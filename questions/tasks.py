import smtplib

import requests
from celery import shared_task
from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail

from .models import Answer
from .sidebar import BEST_MEMBERS_KEY, POPULAR_TAGS_KEY, best_members_from_db, popular_tags_from_db


@shared_task
def refresh_popular_tags():
    cache.set(POPULAR_TAGS_KEY, popular_tags_from_db())


@shared_task
def refresh_best_members():
    cache.set(BEST_MEMBERS_KEY, best_members_from_db())


@shared_task(autoretry_for=(requests.ConnectionError, requests.Timeout), retry_backoff=True)
def publish_new_answer(answer_id):
    if not settings.CENTRIFUGO_API_KEY:
        return

    answer = Answer.objects.filter(pk=answer_id).values("id", "question_id").first()
    if answer is None:
        return

    response = requests.post(
        f"{settings.CENTRIFUGO_API_URL.rstrip('/')}/publish",
        headers={"X-API-Key": settings.CENTRIFUGO_API_KEY},
        json={
            "channel": f"answers:{answer['question_id']}",
            "data": {"answer_id": str(answer["id"])},
        },
        timeout=5,
    )
    response.raise_for_status()
    response_data = response.json()
    if "error" in response_data:
        raise RuntimeError(f"Centrifugo: {response_data['error']}")


@shared_task(autoretry_for=(OSError, smtplib.SMTPServerDisconnected), retry_backoff=True)
def email_question_author(answer_id):
    answer = Answer.objects.select_related("question__author", "author__profile").filter(pk=answer_id).first()
    if answer is None or not answer.question.author.email:
        return

    question = answer.question
    url = f"{settings.SITE_URL}{question.get_absolute_url()}"
    writer = getattr(getattr(answer.author, "profile", None), "display_name", "") or answer.author.get_username()
    subject = "Новый ответ на ваш вопрос в AskBabenkova"
    message = (
        f"На вопрос «{question.title}» появился новый ответ.\n\n"
        f"{writer}: {answer.text}\n\n{url}"
    )
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [question.author.email])
