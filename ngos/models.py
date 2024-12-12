from django.db import models
from ckeditor.fields import RichTextField

# Create your models here.

class Category(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name_plural = "categories"

    name = models.CharField(max_length=200)
    order = models.IntegerField(default=0)

    def __str__(self):
        return self.name

class Ngo(models.Model):
    name = models.CharField(max_length=100)
    featured_image = models.ImageField(null=True, blank=True, upload_to="ngos/")
    description = RichTextField()
    category = models.CharField(max_length=50, null=True, blank=True)
    address = models.CharField(max_length=500)
    summary = RichTextField(default="", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class NGOCause(models.Model):
    ngo = models.ForeignKey(Ngo, on_delete=models.CASCADE, related_name="causes")
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    target_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.ngo.name})"
