from django.contrib import admin
from .models import Donation, DonationAllocation, DonationReceipt


class DonationAllocationInline(admin.TabularInline):
    model = DonationAllocation
    extra = 0
    fields = ('ngo', 'amount', 'percentage')


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'fundraising_event', 'status', 'created_at')
    list_filter = ('status', 'is_anonymous', 'created_at')
    search_fields = ('donor__email', 'donor_name', 'donor_email')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [DonationAllocationInline]


@admin.register(DonationReceipt)
class DonationReceiptAdmin(admin.ModelAdmin):
    list_display = ('receipt_number', 'donation', 'fiscal_year', 'issued_date', 'email_sent')
    list_filter = ('fiscal_year', 'email_sent')
    search_fields = ('receipt_number',)
    readonly_fields = ('created_at',)
