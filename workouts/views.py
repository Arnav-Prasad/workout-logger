from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.db import transaction
from .forms import SetFormSet, WorkoutForm, ExerciseForm

@login_required
def workout_list(request):
    workouts = request.user.workouts.all()
    return render(request, "workouts/workout_list.html", {"workouts": workouts})

@login_required
def workout_detail(request, pk):
    workouts = get_object_or_404(request.user.workouts, pk=pk)
    return render(request, "workouts/workout.html", {"workout": workouts})

@login_required
def workout_create(request):
    if request.method == "POST":
        form = WorkoutForm(request.POST)
        formset = SetFormSet(request.POST, form_kwargs={"user": request.user})
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                workout = form.save(commit=False)
                workout.user = request.user
                workout.save()
                formset.instance = workout
                formset.save()
            return redirect("workouts:session", pk=workout.pk)
    else:
        form = WorkoutForm(initial={"date": timezone.localdate()})
        formset = SetFormSet(form_kwargs={"user": request.user})
    return render(request, "workouts/workout_form.html", {"form": form, "formset": formset})

@login_required
def exercise_create(request):
    if request.method == "POST":
        form = ExerciseForm(request.POST)
        if form.is_valid():
            exercise = form.save(commit=False)
            exercise.owner = request.user
            exercise.save()
            return redirect("workouts:workout_create")
    else:
        form = ExerciseForm()
    return render(request, "workouts/exercise_form.html", {"form": form})