from django.contrib import admin
from .models import Exam


# Register your models here.

@admin.register(Exam)
# Register your models here.


class OrganisationAdmin(admin.ModelAdmin):
	list_display = ('date', 'location')