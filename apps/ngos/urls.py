from django.urls import path

from . import views

urlpatterns = [
    #path('', views.index, name='index'),
    path('', views.index, name='all_ngos'),
    path('<int:pk>', views.ngoDetail, name='single_ngo'),
    path('create/', views.CreateNgo.as_view(), name='create_ngo'),
]
