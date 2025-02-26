from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import GroupTest
from .forms import GroupTestForm

@login_required
def group_test_create(request):
    if request.method == 'POST':
        form = GroupTestForm(request.POST)
        if form.is_valid():
            group_test = form.save(commit=False)
            group_test.created_by = request.user
            group_test.save()
            return redirect('group_test_detail', id=group_test.id)
    else:
        form = GroupTestForm()
    return render(request, 'group_tests/create.html', {'form': form})

@login_required
def group_test_detail(request, id):
    group_test = get_object_or_404(GroupTest, id=id)
    if group_test.created_by != request.user:
        return HttpResponseForbidden("You do not have access to this test.")
    return render(request, 'group_tests/detail.html', {'group_test': group_test})

@login_required
def group_test_update(request, id):
    group_test = get_object_or_404(GroupTest, id=id, created_by=request.user)
    if request.method == 'POST':
        form = GroupTestForm(request.POST, instance=group_test)
        if form.is_valid():
            form.save()
            return redirect('group_test_detail', id=group_test.id)
    else:
        form = GroupTestForm(instance=group_test)
    return render(request, 'group_tests/update.html', {'form': form, 'group_test': group_test})

@login_required
def group_test_delete(request, id):
    group_test = get_object_or_404(GroupTest, id=id, created_by=request.user)
    if request.method == 'POST':
        group_test.delete()
        return redirect('upcoming_group_tests')
    return render(request, 'group_tests/delete.html', {'group_test': group_test})

@login_required
def upcoming_group_tests(request):
    group_tests = GroupTest.objects.order_by('exam_datetime')
    return render(request, 'group_tests/upcoming.html', {'group_tests': group_tests})
