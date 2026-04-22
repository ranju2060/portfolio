from django.urls import path
from . import views

app_name = "quiz"

urlpatterns = [
    path('<str:subject>/', views.question_page, name='quiz_page'),
    path("result/", views.result_page, name="result"),
    
    path("api/start/<str:topic>/", views.StartQuizAPI.as_view(), name="start"),
    path("api/question/<str:subject>/", views.QuestionAPI.as_view(), name="question_api"),
    path("api/answer/", views.AnswerAPI.as_view(), name="answer"),
    path("api/result/", views.ResultAPI.as_view(), name="result_api"),
    path('api/retry/<str:subject>/', views.StartRetryAPI.as_view(), name='retry_quiz'), 
    
    path('retry/<str:subject>/', views.retry_page, name='retry'), 
]
