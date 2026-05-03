from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from apps.group_tests.models import GroupTest

import json

@login_required
def dashboard(request):
    user = request.user

    #print(json.dumps([{"name":user.first_name}], sort_keys=True, indent=4))
    context = {
        'user': user,
    }
    return render(request, 'users/dashboard.html', context)


@login_required
def user_group_tests(request):
    group_tests = GroupTest.objects.filter(created_by=request.user)
    context = {
        'group_tests': group_tests,
    }
    return render(request, 'users/group_tests.html', context)
