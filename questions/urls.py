from django.urls import path

from . import views

app_name = "questions"

urlpatterns = [
    path("", views.index, name="index"),
    path("hot/", views.hot, name="hot"),
    path("search/", views.search, name="search"),
    path("search/suggestions/", views.search_suggestions, name="search_suggestions"),
    path("realtime/token/", views.connection_token, name="connection_token"),
    path(
        "question/<int:question_id>/answers/<int:answer_id>/",
        views.realtime_answer,
        name="realtime_answer",
    ),
    path("tag/<str:tag_name>/", views.tag, name="tag"),
    path(
        "question/<int:question_id>/",
        views.question_detail,
        name="question_detail",
    ),
    path("ask/", views.ask, name="ask"),
    path("ajax/question/vote/", views.vote_question, name="vote_question"),
    path("ajax/answer/vote/", views.vote_answer, name="vote_answer"),
    path("ajax/answer/correct/", views.correct_answer, name="correct_answer"),
]
