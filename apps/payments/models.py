from django.db import models
from django.core.validators import MinValueValidator
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid

User = get_user_model()


class PaymentMethod(models.Model):
    TYPE_CHOICES = [
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('upi', 'UPI'),
        ('netbanking', 'Net Banking'),
        ('wallet', 'Wallet'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=50, unique=True)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    is_active = models.BooleanField(default=True)
    processing_fee_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0)]
    )
    fixed_processing_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0)]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payment_methods'
        verbose_name = 'Payment Method'
        verbose_name_plural = 'Payment Methods'

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"

    def calculate_processing_fee(self, amount):
        percentage_fee = (amount * self.processing_fee_percentage) / 100
        return percentage_fee + self.fixed_processing_fee


class PaymentTransaction(models.Model):
    STATUS_CHOICES = [
        ('initiated', 'Initiated'),
        ('processing', 'Processing'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('cancelled', 'Cancelled'),
    ]

    donation = models.ForeignKey(
        'donations.Donation',
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    transaction_ref = models.CharField(
        max_length=100,
        unique=True,
        default=uuid.uuid4,
        help_text='Unique transaction reference'
    )
    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    gateway_name = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text='Payment gateway used'
    )
    gateway_transaction_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text='Transaction ID from payment gateway'
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    currency = models.CharField(max_length=3, default='INR')
    processing_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0)]
    )
    net_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Amount after fees'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    failure_reason = models.TextField(blank=True, null=True)
    payment_date = models.DateTimeField(null=True, blank=True)
    refund_date = models.DateTimeField(null=True, blank=True)
    refund_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )
    refund_reason = models.TextField(blank=True, null=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payment_transactions'
        verbose_name = 'Payment Transaction'
        verbose_name_plural = 'Payment Transactions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['transaction_ref']),
            models.Index(fields=['donation']),
            models.Index(fields=['status']),
            models.Index(fields=['gateway_transaction_id']),
            models.Index(fields=['payment_date']),
        ]

    def __str__(self):
        return f"Transaction {self.transaction_ref} - {self.status}"

    def save(self, *args, **kwargs):
        if not self.net_amount:
            self.net_amount = self.amount - self.processing_fee
        super().save(*args, **kwargs)


class NGODisbursement(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('on_hold', 'On Hold'),
    ]

    fundraising_event = models.ForeignKey(
        'fundraising.FundraisingEvent',
        on_delete=models.CASCADE,
        related_name='disbursements'
    )
    ngo = models.ForeignKey(
        'ngos.NGO',
        on_delete=models.CASCADE,
        related_name='disbursements'
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    currency = models.CharField(max_length=3, default='INR')
    disbursement_ref = models.CharField(
        max_length=100,
        unique=True,
        default=uuid.uuid4
    )
    bank_transaction_ref = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    disbursement_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_disbursements',
        help_text='Admin who approved disbursement'
    )
    approval_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ngo_disbursements'
        verbose_name = 'NGO Disbursement'
        verbose_name_plural = 'NGO Disbursements'
        indexes = [
            models.Index(fields=['fundraising_event', 'ngo']),
            models.Index(fields=['status']),
            models.Index(fields=['disbursement_date']),
        ]

    def __str__(self):
        return f"Disbursement {self.disbursement_ref} - {self.ngo.name}"

    def approve(self, user):
        self.approved_by = user
        self.approval_date = timezone.now()
        self.status = 'processing'
        self.save(update_fields=['approved_by', 'approval_date', 'status', 'updated_at'])
