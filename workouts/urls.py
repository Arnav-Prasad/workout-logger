from django.urls import path, include
from . import views

app_name = "workouts"
urlpatterns = [
    path("", views.workout_list, name="workout_list"),
    path("workouts/<int:pk>/", views.workout_detail, name="session")
]