from django.contrib import admin
from django import forms
from .models import SchoolClass, Subject, ClassSubject, Topic


class SchoolClassForm(forms.ModelForm):
    subjects = forms.ModelMultipleChoiceField(
        queryset=Subject.objects.order_by("name"),  # Order subjects alphabetically
        widget=forms.CheckboxSelectMultiple,  # Display as multi-checkbox
        required=False
    )

    class Meta:
        model = SchoolClass
        fields = ['name', 'slug', 'shortname', 'subjects']  # Include the subjects field

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['subjects'].initial = self.instance.subjects.values_list('id', flat=True)  # Pre-select subjects


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    form = SchoolClassForm
    list_display = ('id', 'name', 'shortname', 'created_at'   )
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}  # Auto-generate slug from name
    list_filter = ('created_at', 'updated_at')

    def save_model(self, request, obj, form, change):
        """Save SchoolClass and update ClassSubject relationships."""
        super().save_model(request, obj, form, change)

        # If subjects are selected, update the ClassSubject table
        if "subjects" in form.cleaned_data:
            selected_subjects = form.cleaned_data["subjects"]
            ClassSubject.objects.filter(school_class=obj).delete()  # Remove old mappings
            for subject in selected_subjects:
                ClassSubject.objects.create(school_class=obj, subject=subject)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_at')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('created_at', 'updated_at')

'''
@admin.register(ClassSubject)
class ClassSubjectAdmin(admin.ModelAdmin):
    list_display = ('school_class', 'subject')
    search_fields = ('school_class__name', 'subject__name')
    list_filter = ('school_class', 'subject')
'''


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug', 'school_class', 'subject', 'difficulty_level', 'created_at')
    search_fields = ('name', 'school_class__name', 'subject__name')
    list_filter = ('school_class', 'subject', 'difficulty_level')

