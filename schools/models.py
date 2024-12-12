from django.db import models
from addresses.models import Address  # Importing the Address model

class Board(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class School(models.Model):
    name = models.CharField(max_length=100)
    founded_date = models.DateField(null=True, blank=True)
    board = models.ForeignKey(Board, on_delete=models.CASCADE, related_name="schools")
    address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, blank=True, related_name="schools")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
