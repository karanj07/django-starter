from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.contrib.auth import get_user_model
from datetime import timedelta

User = get_user_model()

class FundraisingEventManager(models.Manager):
    """Custom manager for FundraisingEvent"""
    
    def active(self):
        return self.filter(status='active', end_date__gte=timezone.now())
    
    def expired(self):
        return self.filter(end_date__lt=timezone.now()).update(status='expired')


class FundraisingEvent(models.Model):
    """Main model for fundraising campaigns"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ]
    
    CURRENCY_CHOICES = [
        ('INR', 'Indian Rupee'),
        ('USD', 'US Dollar'),
        ('EUR', 'Euro'),
    ]
    
    organizer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='organized_fundraisers',
        help_text='User who created the fundraiser'
    )
    title = models.CharField(max_length=255)
    description = models.TextField(help_text='Personal note/description from organizer')
    target_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Target fundraising amount'
    )
    raised_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0)],
        help_text='Current raised amount'
    )
    currency = models.CharField(
        max_length=3,
        choices=CURRENCY_CHOICES,
        default='INR'
    )
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(help_text='Deadline for fundraising')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )
    is_public = models.BooleanField(default=True, help_text='Public visibility flag')
    cover_image_url = models.URLField(max_length=500, blank=True, null=True)
    thank_you_message = models.TextField(
        blank=True,
        null=True,
        help_text='Message shown to donors after donation'
    )
    min_donation_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=100.00,
        validators=[MinValueValidator(0)]
    )
    max_donation_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=100000.00,
        validators=[MinValueValidator(0)]
    )
    total_donors = models.IntegerField(default=0, help_text='Count of unique donors')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Many-to-many relationship with NGOs through junction table
    ngos = models.ManyToManyField(
        'ngos.NGO',
        through='FundraisingEventNGO',
        related_name='fundraising_events'
    )
    
    objects = FundraisingEventManager()
    
    class Meta:
        db_table = 'fundraising_events'
        verbose_name = 'Fundraising Event'
        verbose_name_plural = 'Fundraising Events'
        indexes = [
            models.Index(fields=['organizer']),
            models.Index(fields=['status']),
            models.Index(fields=['end_date']),
            models.Index(fields=['status', 'end_date'], name='idx_active_events'),
        ]
        
    def __str__(self):
        return f"{self.title} by {self.organizer}"
    
    def save(self, *args, **kwargs):
        # Set default deadline to 45 days if not provided
        if not self.pk and not self.end_date:
            self.end_date = self.start_date + timedelta(days=45)
        super().save(*args, **kwargs)
    
    @property
    def progress_percentage(self):
        """Calculate fundraising progress percentage"""
        if self.target_amount == 0:
            return 0
        return min((self.raised_amount / self.target_amount) * 100, 100)
    
    def can_accept_donations(self):
        """Check if event can accept donations"""
        return self.status == 'active' and self.end_date >= timezone.now()


class FundraisingEventNGO(models.Model):
    """Junction table linking fundraising events with NGOs"""
    
    fundraising_event = models.ForeignKey(
        FundraisingEvent,
        on_delete=models.CASCADE,
        related_name='event_ngos'
    )
    ngo = models.ForeignKey(
        'ngos.NGO',
        on_delete=models.CASCADE,
        related_name='ngo_events'
    )
    allocation_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text='Percentage of funds for this NGO'
    )
    allocation_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0)],
        help_text='Actual amount allocated to this NGO'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'fundraising_event_ngos'
        verbose_name = 'Fundraising Event NGO'
        verbose_name_plural = 'Fundraising Event NGOs'
        unique_together = [['fundraising_event', 'ngo']]
        indexes = [
            models.Index(fields=['fundraising_event']),
            models.Index(fields=['ngo']),
        ]
        
    def __str__(self):
        return f"{self.fundraising_event.title} - {self.ngo.name} ({self.allocation_percentage}%)"
    
    def clean(self):
        """Validate that total allocation doesn't exceed 100% and max 2 NGOs"""
        from django.core.exceptions import ValidationError
        
        # Check maximum 2 NGOs per event
        existing_ngos = FundraisingEventNGO.objects.filter(
            fundraising_event=self.fundraising_event
        ).exclude(pk=self.pk).count()
        
        if existing_ngos >= 2:
            raise ValidationError("A fundraising event can have maximum 2 NGOs")
        
        # Check total allocation percentage
        total_percentage = FundraisingEventNGO.objects.filter(
            fundraising_event=self.fundraising_event
        ).exclude(pk=self.pk).aggregate(
            total=models.Sum('allocation_percentage')
        )['total'] or 0
        
        if total_percentage + self.allocation_percentage > 100:
            raise ValidationError("Total allocation percentage cannot exceed 100%")


class FundraisingUpdate(models.Model):
    """Model for updates posted by organizers about their fundraising events"""
    
    fundraising_event = models.ForeignKey(
        FundraisingEvent,
        on_delete=models.CASCADE,
        related_name='updates'
    )
    title = models.CharField(max_length=255)
    content = models.TextField()
    image_url = models.URLField(max_length=500, blank=True, null=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='fundraising_updates'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'fundraising_updates'
        verbose_name = 'Fundraising Update'
        verbose_name_plural = 'Fundraising Updates'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['fundraising_event', '-created_at']),
        ]
        
    def __str__(self):
        return f"Update: {self.title}"