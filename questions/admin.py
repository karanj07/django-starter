from django.contrib import admin, messages
from django.utils.html import format_html
from django import forms
from django.shortcuts import render
from django.contrib.auth import get_user_model
from ckeditor.widgets import CKEditorWidget
from .models import Question, Option
from syllabus.models import Topic

CustomUser = get_user_model()


# Custom Form for CKEditor Integration with searchable topic dropdown
class QuestionAdminForm(forms.ModelForm):

    class Meta:
        model = Question
        fields = '__all__'
        widgets = {
            'content': CKEditorWidget(),  # Enable rich text editor for questions
        }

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

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.pk:  # If new instance, set created_by
            instance.created_by = self.current_user
        if commit:
            instance.save()
        return instance


class OptionAdminForm(forms.ModelForm):
    class Meta:
        model = Option
        fields = '__all__'
        widgets = {
            'option_text': CKEditorWidget(),  # Enable rich text editor for options
        }


# Inline options for Question Admin
class OptionInline(admin.TabularInline):  
    model = Option
    form = OptionAdminForm
    extra = 0  # Default extra is 0

    def get_extra(self, request, obj=None, **kwargs):
        return 4 if obj is None else 0  # Show extra fields only when creating


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    form = QuestionAdminForm
    list_display = ('short_content', 'topic', 'difficulty_level', 'created_by_name', 'is_validated', 'is_proofread', 'created_at')
    list_filter = ('topic', 'difficulty_level', 'is_validated', 'is_proofread', 'created_at')
    search_fields = ('content', 'topic__name', 'created_by__first_name', 'created_by__last_name')
    autocomplete_fields = ['topic']  # Enable autocomplete search for topic
    inlines = [OptionInline]  # Enable inline options editing

    def get_form(self, request, obj=None, **kwargs):
        """Attach the logged-in user to the form instance"""
        form = super().get_form(request, obj, **kwargs)
        form.current_user = request.user
        return form

    def created_by_name(self, obj):
        """Show the name of the creator instead of email"""
        return obj.created_by.get_full_name() if obj.created_by else "-"

    created_by_name.short_description = "Created By"

    def short_content(self, obj):
        return format_html(f"{obj.content[:50]}...")  # Show a short preview of content

    short_content.short_description = "Question"
