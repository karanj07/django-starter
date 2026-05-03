from django.contrib import admin, messages
from django.utils.html import format_html
from django import forms
import csv
from django.http import HttpResponseRedirect
from django.urls import path
from django.shortcuts import render
from django.contrib.auth import get_user_model
from ckeditor.widgets import CKEditorWidget
from .models import Question, Option
from apps.syllabus.models import Topic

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


    # Inject custom button next to "Add Question"
    def changelist_view(self, request, extra_context=None):
        if extra_context is None:
            extra_context = {}

        extra_context["csv_import_button"] = format_html(
            '<div class="bulk-import-button" style="margin-bottom:20px">'
            '<a class="button" href="import/" style="background: #e3ad44; color: white; padding: 8px 12px; text-decoration: none; border-radius: 4px;">'
            '📂 Bulk Import</a></div>'
        )
        return super().changelist_view(request, extra_context=extra_context)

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


    # Custom Admin Action for Bulk Import
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('import/', self.import_questions_view, name='import_questions'),
        ]
        return custom_urls + urls

    def import_questions_view(self, request):
        """Custom admin page to import questions from CSV"""
        if request.method == "POST" and request.FILES.get("csv_file"):
            csv_file = request.FILES["csv_file"]
            decoded_file = csv_file.read().decode('utf-8').splitlines()
            reader = csv.DictReader(decoded_file)

            success_count = 0
            failed_rows = []
            
            for row in reader:

                topic_name = row.get("topic_name").strip()
                topic_id = row.get("topic_id").strip()
                try:
                    topic = Topic.objects.get(id=topic_id)
                except Topic.DoesNotExist:
                    failed_rows.append(row)
                    continue

                question = Question.objects.create(
                    content=row.get("content", "").strip(),
                    topic=topic,
                    difficulty_level=int(row.get("difficulty_level", 0)) if row.get("difficulty_level") else None,
                    created_by=request.user,  # Automatically assign the logged-in user
                    is_validated=row.get("is_validated", "False").strip().lower() == "true",
                    is_proofread=row.get("is_proofread", "False").strip().lower() == "true",
                )

                # Add options
                options = [
                    row.get("option_1", "").strip(),
                    row.get("option_2", "").strip(),
                    row.get("option_3", "").strip(),
                    row.get("option_4", "").strip(),
                ]
                correct_answer = row.get("correct_answer", "").strip()

                for option_text in options:
                    if option_text:
                        Option.objects.create(
                            question=question,
                            option_text=option_text,
                            is_correct=option_text == correct_answer,
                        )

                success_count += 1

            if success_count:
                self.message_user(request, f"Successfully imported {success_count} questions.", messages.SUCCESS)
            if failed_rows:
                self.message_user(request, f"Some questions could not be imported due to missing topics.", messages.WARNING)

            return HttpResponseRedirect("../")

        context = {
            'title': "Import Questions from CSV",
            'opts': self.model._meta,
        }
        return render(request, "admin/import_questions.html", context)

