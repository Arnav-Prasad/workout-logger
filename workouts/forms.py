from django import forms
from .models import Set, Workout

class WorkoutForm(forms.ModelForm):
    class Meta:
        model = Workout
        fields = ["date", "notes"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

SetFormSet = forms.inlineformset_factory(
    Workout,
    Set,
    fields=["exercise", "set_number", "weight", "reps"],
    extra=5,
    can_delete=False,
)