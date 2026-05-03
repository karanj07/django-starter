from django.contrib import admin
from .models import Ngo


# Register your models here.

#admin.site.register(Ngo)
@admin.register(Ngo)

class NgoAdmin(admin.ModelAdmin):
	list_display = ('name', 'address')
	ordering = ('name', ) # comma because it needs to be a tuple, -name will sort in reverse order
	search_fields = ("name", "address")