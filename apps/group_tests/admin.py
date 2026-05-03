from django.contrib import admin, messages
from django import forms
from django.utils.html import format_html
from django.contrib.auth import get_user_model
from django.forms import ModelForm
from .models import GroupTest, GroupTestQuestion, GroupTestStudent, GroupTestTopic
from apps.questions.models import Question
from apps.accounts.models import CustomUser
from apps.syllabus.models import Topic, SchoolClass, Subject

CustomUser = get_user_model()

# Admin Form for GroupTest
class GroupTestAdminForm(forms.ModelForm):
    class Meta:
        model = GroupTest
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        """Limit created_by choices to staff and admins with subgroup labels"""
        super().__init__(*args, **kwargs)
        staff_users = CustomUser.objects.filter(is_staff=True)

        self.fields['created_by'].queryset = staff_users
        self.fields['created_by'].widget.choices = self.get_user_choices(staff_users)
        

    def get_user_choices(self, users):
        """Group users into Admin and Staff categories in the dropdown"""
        admins = users.filter(is_superuser=True)
        staff = users.filter(is_superuser=False)

        choices = []
        if admins.exists():
            choices.append(("Admins", [(user.id, user.get_full_name()) for user in admins]))
        if staff.exists():
            choices.append(("Staff", [(user.id, user.get_full_name()) for user in staff]))

        return choices


# Inline for managing test questions
class GroupTestQuestionInline(admin.TabularInline):
    model = GroupTestQuestion
    extra = 0
    fields = ('question', 'score')
    # autocomplete_fields = ['question']


    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Filter topics based on selected class and subject in GroupTest"""
        if db_field.name == "question":
            obj_id = request.resolver_match.kwargs.get("object_id")
            if obj_id:
                try:
                    group_test = GroupTest.objects.get(pk=obj_id)
                    # Get all topics associated with the test
                    topics = GroupTestTopic.objects.filter(group_test=group_test).values_list('topic', flat=True)
                    queryset = Question.objects.filter(topic__in=topics)
                    kwargs["queryset"] = queryset if queryset.exists() else Question.objects.all()
                except GroupTest.DoesNotExist:
                    kwargs["queryset"] = Question.objects.none()  # Empty queryset if GroupTest is not found
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def get_extra(self, request, obj=None, **kwargs):
        return 2 if obj is None else 0  # Show extra fields when creating new


# Inline for managing test students
class GroupTestStudentInline(admin.TabularInline):
    model = GroupTestStudent
    extra = 0
    fields = ('student',)
    autocomplete_fields = ['student']


# Inline for managing test topics
class GroupTestTopicInline(admin.TabularInline):
    model = GroupTestTopic
    extra = 0
    fields = ('topic', )
    # autocomplete_fields = ['topic'] # does not work with formfield_for_foreignkey

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Filter topics based on selected class and subject in GroupTest"""
        if db_field.name == "topic":
            obj_id = request.resolver_match.kwargs.get("object_id")
            if obj_id:
                try:
                    group_test = GroupTest.objects.get(pk=obj_id)
                    queryset = Topic.objects.filter(
                        school_class=group_test.school_class, 
                        subject=group_test.subject
                    )
                    kwargs["queryset"] = queryset if queryset.exists() else Topic.objects.all()  # Default to all topics if empty
                except GroupTest.DoesNotExist:
                    kwargs["queryset"] = Topic.objects.none()  # Empty queryset if GroupTest is not found
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(GroupTest)
class GroupTestAdmin(admin.ModelAdmin):
    form = GroupTestAdminForm
    list_display = ('id','exam_datetime', 'school_class', 'subject', 'total_questions', 'total_score', 'created_by_name')
    list_filter = ('subject', 'school_class', 'exam_datetime')
    search_fields = ('subject__name', 'school_class__name', 'created_by__username')
    autocomplete_fields = ['school_class', 'subject']
    inlines = [GroupTestTopicInline, GroupTestQuestionInline, GroupTestStudentInline]

    def get_fields(self, request, obj=None):
        fields = [
            'exam_datetime', 'duration_minutes', 'total_score', 
            'total_questions', 'is_online', 'exam_center', 
            'difficulty_level', 'school_class', 'subject', 'created_by'
        ]
        return fields

    def get_changeform_initial_data(self, request):
        """Set default values for duration, total questions, and total score"""
        return {
            'duration_minutes': 60,
            'total_questions': 20,
            'total_score': 100
        }

    def created_by_name(self, obj):
        """Show the name of the creator instead of email"""
        return obj.created_by.get_full_name() if obj.created_by else "-"

    created_by_name.short_description = "Created By"

    def save_model(self, request, obj, form, change):
        """Set `created_by` automatically when creating a new test"""
        if not obj.pk:  
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
