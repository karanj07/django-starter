from django import forms
from .models import GroupTest

class GroupTestForm(forms.ModelForm):
    class Meta:
        model = GroupTest
        fields = ['exam_datetime', 'is_online', 'exam_center', 'difficulty_level' , 'school_class', 'subject', 'duration_minutes']
