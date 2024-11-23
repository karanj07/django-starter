from django.contrib import admin
from .models import Organisation

@admin.register(Organisation)
# Register your models here.


class OrganisationAdmin(admin.ModelAdmin):
	list_display = ('name', 'address')