import re
from django.db import models
from django.utils.text import slugify

class SchoolClass(models.Model):
    name = models.CharField(max_length=20, unique=True)  # Class/Grade standard
    slug = models.SlugField(max_length=20, unique=True, blank=True)  # e.g., 5, 6, B-Tech
    shortname = models.CharField(max_length=20, blank=True)  # Short Name
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)

        # Extract only numerals from name for shortname
        extracted_digits = re.sub(r'\D', '', self.name)  # Remove non-digit characters
        if extracted_digits:
            self.shortname = extracted_digits  # Set extracted digits as shortname
        else:
            self.shortname = self.name  # Default to full name if no digits are found


        super().save(*args, **kwargs)

    class Meta:
        verbose_name_plural = "Classes"

    def __str__(self):
        return self.name


class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# Many-to-Many relationship between SchoolClass and Subject
class ClassSubject(models.Model):
    school_class = models.ForeignKey(SchoolClass, on_delete=models.CASCADE, related_name="subjects")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="classes")

    class Meta:
        unique_together = ('school_class', 'subject')

    def __str__(self):
        return f"{self.school_class.name} - {self.subject.name}"


class Topic(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    school_class = models.ForeignKey(SchoolClass, on_delete=models.CASCADE, null=True, blank=True, related_name="topics")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="topics")
    description = models.TextField(null=True, blank=True)
    difficulty_level = models.SmallIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['school_class', 'subject']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.subject.name} - {self.school_class.name})"
