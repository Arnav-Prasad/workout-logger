from django.conf import settings
from django.db import models

class Exercise(models.Model):
    name = models.CharField(max_length=100)
    # No owner = built-in exercise
    owner = models.ForeignKey(settings.AUTH_USER_MODEL,
                              on_delete=models.CASCADE,
                              null=True,
                              blank=True)

    def __str__(self):
        return self.name

class Workout(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL,
                             on_delete=models.CASCADE,
                             related_name="workouts")
    date = models.DateField()
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-date"] # newest first by default

    def __str__(self):
        return f"{self.user} - {self.date}"

class Set(models.Model):
    workout = models.ForeignKey(Workout,
                                on_delete=models.CASCADE,
                                related_name="sets")
    exercise = models.ForeignKey(Exercise,
                                 on_delete=models.RESTRICT)
    set_number = models.PositiveSmallIntegerField()
    weight = models.DecimalField(max_digits=6,
                                 decimal_places=2)
    reps = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["exercise", "set_number"]
        constraints = [
            models.UniqueConstraint(fields=["workout", "exercise", "set_number"],
                                    name="unique_set_per_exercise"),
        ]

    def previous(self):
        """Same exercise, same set number, from this user's most recent earlier workout."""
        return (Set.objects
                .filter(workout__user=self.workout.user,
                        exercise=self.exercise,
                        set_number=self.set_number,
                        workout__date__lt=self.workout.date)
                .order_by("-workout__date")
                .first())

    def is_overload(self):
        prev = self.previous()
        if prev is None:
            return False
        return self.weight > prev.weight or (self.weight == prev.weight and self.reps > prev.reps)

    def __str__(self):
        return f"{self.set_number} - {self.exercise} {self.weight}x{self.reps}"