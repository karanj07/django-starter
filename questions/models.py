from django.db import models
from django.utils.html import format_html
from accounts.models import CustomUser  # Import CustomUser model from the accounts app
from syllabus.models import Topic 
from ckeditor.fields import RichTextField


class Question(models.Model):
    content = RichTextField(null=True, blank=True)  # Supports math symbols
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="questions")
    difficulty_level = models.SmallIntegerField(null=True, blank=True)
    created_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="questions")
    is_validated = models.BooleanField(default=False)
    is_proofread = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return format_html(f"{self.content[:100]}...")  # Return the first 50 characters of the question content


class Option(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="options")
    option_text = RichTextField(null=True, blank=True)  # Supports math symbols
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.option_text} ({'Correct' if self.is_correct else 'Incorrect'})"
