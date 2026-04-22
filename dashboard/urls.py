from django.urls import path
from .views import dashboard_view, start_test, progress_page, progress_api

urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path('start-test/', start_test, name='start_test'),
    path('progress/api/', progress_api, name='progress_api'),
    path('progress/', progress_page, name='progress_page'),
]
