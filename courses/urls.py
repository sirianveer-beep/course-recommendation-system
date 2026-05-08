from django.urls import path
from . import views

urlpatterns = [
    path('course/<int:course_id>/lessons/', views.course_lessons, name='course_lessons'),
]