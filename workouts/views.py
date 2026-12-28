from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

@login_required
def workout_list(request):
    workouts = request.user.workouts.all()
    return render(request, "workouts/workout_list.html", {"workouts": workouts})

@login_required
def workout_detail(request, pk):
    workouts = get_object_or_404(request.user.workouts, pk=pk)
    return render(request, "workouts/workout.html", {"workout": workouts})