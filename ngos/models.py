from django.db import models
from ckeditor.fields import RichTextField
from django.core.validators import RegexValidator, URLValidator
from django.utils import timezone
from django.contrib.auth import get_user_model
from addresses.models import Address  # Importing the Address model

# Create your models here.

class Category(models.Model):
    class Meta:
        ordering = ['id']
        verbose_name_plural = "categories"

    name = models.CharField(max_length=200)
    order = models.IntegerField(default=0)

    def __str__(self):
        return self.name
"""       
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
"""

User = get_user_model()

class Ngo(models.Model):
    """Model for Non-Governmental Organizations"""
    
    name = models.CharField(max_length=255)
    logo_url = models.URLField(max_length=500, blank=True, null=True)
    featured_image = models.ImageField(null=True, blank=True, upload_to="ngos/")
    registration_number = models.CharField(
        max_length=100, 
        unique=True,
        help_text='Government registration number'
    )
    description = RichTextField()
    category = models.CharField(max_length=50, null=True, blank=True)
    mission_statement = models.TextField(blank=True, null=True)
    website = models.URLField(max_length=255, blank=True, null=True)
    email = models.EmailField(max_length=100)
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        validators=[RegexValidator(r'^\+?1?\d{9,15}$')]
    )
    address = models.CharField(max_length=500)
    summary = RichTextField(default="", blank=True)
    is_verified = models.BooleanField(default=False, help_text='NGO verification status')
    verification_date = models.DateTimeField(null=True, blank=True)
    tax_exemption_number = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text='Tax exemption certificate number'
    )
    bank_account_details = models.TextField(
        blank=True,
        null=True,
        help_text='Encrypted bank details'
    )  # Consider using django-encrypted-model-fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ngos'
        verbose_name = 'NGO'
        verbose_name_plural = 'NGOs'
        indexes = [
            models.Index(fields=['registration_number']),
            models.Index(fields=['is_verified']),
        ]
        
    def __str__(self):
        return self.name
    
    def verify(self):
        """Mark NGO as verified"""
        self.is_verified = True
        self.verification_date = timezone.now()
        self.save(update_fields=['is_verified', 'verification_date'])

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
