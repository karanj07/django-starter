from django.db import models

from accounts.models import CustomUser
from orgs.models import Organisation
from ngos.models import Category

from ckeditor.fields import RichTextField 




class Exam(models.Model):
	date = models.DateTimeField()
	user = models.ForeignKey(CustomUser, default=0, related_name='accounts', on_delete=models.SET_DEFAULT)
	ngo = models.ForeignKey(Organisation, default=0, related_name='orgs', on_delete=models.SET_DEFAULT)
	ngo_category = models.ForeignKey(Category, default=0, related_name='ngos', on_delete=models.SET_DEFAULT)
	is_private = models.BooleanField(default=False)
	is_online = models.BooleanField(default=False)
	location = models.CharField(max_length=500)
	difficulty = models.CharField(
        max_length=50,
        choices=[("easy", "Easy"),("normal", "Normal"), ("hard", "Hard")],
        default="normal",
    )
	updated_at = models.DateTimeField(auto_now=True)
	created_at = models.DateTimeField(auto_now_add=True)
#	price = models.IntegerField(default=0)
#	offer = models.BooleanField(default=False)
# Create your models here.


class Invite(models.Model):
	exam = models.ForeignKey(Exam, default=0,on_delete=models.SET_DEFAULT)
	user = models.ForeignKey(CustomUser, default=0, on_delete=models.SET_DEFAULT)
	invited_email = models.CharField(max_length=100)
	is_donor = models.BooleanField(default=False)
	updated_at = models.DateTimeField(auto_now=True)
	created_at = models.DateTimeField(auto_now_add=True)


class Student(models.Model):
	exam = models.ForeignKey(Exam, default=0, on_delete=models.SET_DEFAULT)
	user = models.ForeignKey(CustomUser, default=0, on_delete=models.SET_DEFAULT)