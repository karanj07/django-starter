from django.db import models
from schools.models import School  # Importing the School model
from addresses.models import Address  # Importing the Address model

class ExamCenter(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(max_length=100, null=True, blank=True)
    contact_name = models.CharField(max_length=100, null=True, blank=True)
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="exam_centers")
    address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, blank=True, related_name="exam_centers")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
