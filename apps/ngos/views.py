from django.shortcuts import render
from .forms import NgoForm, NgoModelForm
from .models import Ngo
from django.views import View
from django.contrib import messages #import messages

from django.core.mail import send_mail
from django.conf import settings

# Create your views here.


def index(request):
    #dests = Ngo.objects.all()
    return render(request, "ngos/all.html", {'ngos':Ngo.objects.all()})


def create(request):
    context={'form':NgoModelForm}
    if (request.method== 'POST'):
        if form.is_valid():
            form.save()
        return render(request, "ngos/create.html", context)
    else:
        return render(request, "ngos/create.html", context)

class CreateNgo(View):
    def get(self, request):
        context={'form':NgoModelForm}
        return render(request, "ngos/create.html", context)

    def post(self, request):
        context={'form':NgoModelForm}

        form = NgoModelForm(request.POST)
        if form.is_valid():
            form.save()
            '''
            mail_response = send_mail('New Ngo Form',
            'This is some test ngo message', 
            settings.EMAIL_HOST_USER,
            ['karanj89@gmail.com'], 
            fail_silently=False)
            if mail_response == 1:
                messages.success(request, 'Mail sent successfully.')
            '''

            messages.success(request, 'Request added successfully.')
        else:
            messages.error(request, 'Invalid form submission.')
            messages.error(request, form.errors)

        return render(request, "ngos/create.html", context)



def ngoDetail(request, pk):
    obj = Ngo.objects.get(pk=pk)

    return render(request, "ngos/single.html", {'ngo':obj})

