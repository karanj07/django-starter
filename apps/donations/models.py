from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid

User = get_user_model()


class Donation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('cancelled', 'Cancelled'),
    ]

    donor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='donations',
        help_text='User making the donation, null for anonymous'
    )
    fundraising_event = models.ForeignKey(
        'fundraising.FundraisingEvent',
        on_delete=models.CASCADE,
        related_name='donations'
    )
    amount = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    currency = models.CharField(max_length=3, default='INR')
    donor_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='For anonymous donations or non-users'
    )
    donor_email = models.EmailField(max_length=100, blank=True, null=True)
    donor_phone = models.CharField(max_length=20, blank=True, null=True)
    message = models.TextField(
        blank=True,
        null=True,
        help_text='Donor message to organizer'
    )
    is_anonymous = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'donations'
        verbose_name = 'Donation'
        verbose_name_plural = 'Donations'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['donor']),
            models.Index(fields=['fundraising_event']),
            models.Index(fields=['status']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        donor_display = self.donor_name or (self.donor.get_full_name() if self.donor else 'Anonymous')
        return f"{donor_display} - {self.amount} {self.currency}"

    def mark_completed(self):
        self.status = 'completed'
        self.save(update_fields=['status', 'updated_at'])

        from django.db.models import F
        self.fundraising_event.raised_amount = F('raised_amount') + self.amount
        self.fundraising_event.save(update_fields=['raised_amount'])


class DonationAllocation(models.Model):
    donation = models.ForeignKey(
        Donation,
        on_delete=models.CASCADE,
        related_name='allocations'
    )
    ngo = models.ForeignKey(
        'ngos.NGO',
        on_delete=models.CASCADE,
        related_name='donation_allocations'
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'donation_allocations'
        verbose_name = 'Donation Allocation'
        verbose_name_plural = 'Donation Allocations'
        indexes = [
            models.Index(fields=['donation']),
            models.Index(fields=['ngo']),
        ]

    def __str__(self):
        return f"{self.donation} - {self.ngo.name}: {self.amount}"


class DonationReceipt(models.Model):
    donation = models.OneToOneField(
        Donation,
        on_delete=models.CASCADE,
        related_name='receipt'
    )
    receipt_number = models.CharField(
        max_length=100,
        unique=True,
        default=uuid.uuid4
    )
    issued_date = models.DateTimeField(default=timezone.now)
    fiscal_year = models.CharField(max_length=10)
    pdf_url = models.URLField(max_length=500, blank=True, null=True)
    email_sent = models.BooleanField(default=False)
    email_sent_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'donation_receipts'
        verbose_name = 'Donation Receipt'
        verbose_name_plural = 'Donation Receipts'
        indexes = [
            models.Index(fields=['receipt_number']),
            models.Index(fields=['fiscal_year']),
        ]

    def __str__(self):
        return f"Receipt {self.receipt_number}"

    def save(self, *args, **kwargs):
        if not self.fiscal_year:
            year = self.issued_date.year
            if self.issued_date.month >= 4:  # Indian fiscal year starts April 1
                self.fiscal_year = f"{year}-{year+1}"
            else:
                self.fiscal_year = f"{year-1}-{year}"
        super().save(*args, **kwargs)
