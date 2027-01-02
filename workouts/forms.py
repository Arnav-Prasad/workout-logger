from django import forms
from django.db.models import Q
from .models import Exercise, Set, Workout

class WorkoutForm(forms.ModelForm):
    class Meta:
        model = Workout
        fields = ["date", "notes"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

class ExerciseForm(forms.ModelForm):
    class Meta:
        model = Exercise
        fields = ["name"]

class SetForm(forms.ModelForm):
    class Meta:
        model = Set
        fields = ["exercise", "set_number", "weight", "reps"]

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["exercise"].queryset = Exercise.objects.filter(
            Q(owner=None) | Q(owner=user)
        ).order_by("name")

SetFormSet = forms.inlineformset_factory(
    Workout,
    Set,
    form=SetForm,
    extra=5,
    can_delete=False,
)