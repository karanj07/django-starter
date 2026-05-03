import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from .forms import GroupTestForm
from django.utils.timezone import now
from .models import GroupTest, GroupTestStudent, GroupTestQuestion, GroupTestStudentAnswer
from apps.questions.models import Question, Option
from apps.accounts.models import CustomUser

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

def group_test_delete(request, id):
    group_test = get_object_or_404(GroupTest, id=id, created_by=request.user)
    if request.method == 'POST':
        group_test.delete()
        return redirect('upcoming_group_tests')
    return render(request, 'group_tests/delete.html', {'group_test': group_test})

def public_group_tests(request): 
    current_time = now()

    # Split Group Tests into Upcoming and Past
    upcoming_tests = GroupTest.objects.filter(exam_datetime__gte=current_time).order_by('exam_datetime')
    past_tests = GroupTest.objects.filter(exam_datetime__lt=current_time).order_by('-exam_datetime')

    return render(request, 'group_tests/public.html', {
        'upcoming_group_tests': upcoming_tests,
        'past_group_tests': past_tests
    })
    #return render(request, 'group_tests/public.html', {'group_tests': group_tests})


def group_test_detail(request, id):
    group_test = get_object_or_404(GroupTest, id=id)
    if group_test.created_by != request.user:
        return HttpResponseForbidden("You do not have access to this test.")
    return render(request, 'group_tests/single.html', {'group_test': group_test})


def group_test_exam(request, id):
    group_test = get_object_or_404(GroupTest, id=id)
    test_questions = GroupTestQuestion.objects.filter(group_test=group_test).select_related('question')

    # Convert questions and options to JSON
    questions_data = []
    for test_question in test_questions:
        question = test_question.question
        options = Option.objects.filter(question=question).values("id", "option_text", "is_correct")
        
        questions_data.append({
            "id": question.id,
            "content": question.content,
            "difficulty_level": question.difficulty_level,
            "options": list(options),
        })

    context = {
        "group_test": group_test,
        "test_questions": questions_data,
        "total_ques": test_questions.count(),
        "exam_start_time": group_test.exam_datetime.isoformat(),
        "exam_end_time": group_test.exam_datetime.isoformat(),
    }
    return render(request, "group_tests/exam.html", context)


@csrf_exempt
def save_student_answer(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            student_id = request.user.id  # Get logged-in student
            question_id = data.get("question_id")
            answer_choice = data.get("answer_choice")
            is_skipped = data.get("is_skipped", False)

            # Get question object
            gt_question = GroupTestQuestion.objects.get(question=question_id)
            # Check if an answer already exists
            answer, created = GroupTestStudentAnswer.objects.update_or_create(
                student_id=student_id,
                group_test_question=gt_question,
                defaults={
                    "answer_choice": answer_choice,
                    "is_skipped": is_skipped,
                    "is_correct": gt_question.question.options.filter(option_text=answer_choice, is_correct=True).exists(),
                }
            )

            return JsonResponse({"status": "success", "message": "Answer saved successfully!"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    return JsonResponse({"status": "error", "message": "Invalid request"}, status=400)


def group_test_result(request, id):
    group_test = get_object_or_404(GroupTest, id=id)
    students = GroupTestStudent.objects.filter(group_test=group_test).select_related('student')
    questions = GroupTestQuestion.objects.filter(group_test=group_test).select_related('question')

    student_data = []

    for student in students:
        answers = {ans.group_test_question.id: ans for ans in GroupTestStudentAnswer.objects.filter(student=student.student)}
        
        student_attempts = []
        total_attempted = 0
        total_correct = 0

        for question in questions:
            answer = answers.get(question.id)
            if answer:
                if answer.is_skipped:
                    student_attempts.append('<i class="bi bi-dash-circle text-warning"></i>')  # Skipped
                elif answer.is_correct:
                    student_attempts.append('<i class="bi bi-check-circle text-success"></i>')  # Correct
                    total_correct += 1
                else:
                    student_attempts.append('<i class="bi bi-x-circle text-danger"></i>')  # Incorrect
                total_attempted += 1
            else:
                student_attempts.append("")  # Not attempted

        total_time = (student.end_time - student.start_time).total_seconds() if student.start_time and student.end_time else 0
        final_score = student.score if student.score else 0

        student_data.append({
            "name": student.student.username,
            "attempts": student_attempts,
            "total_time": total_time,
            "total_attempted": total_attempted,
            "total_correct": total_correct,
            "final_score": final_score
        })

    return render(request, "group_tests/result.html", {
        "group_test": group_test,
        "questions": questions,
        "student_data": student_data
    })
