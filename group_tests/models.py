from django.db import models
from accounts.models import CustomUser
from exam_centers.models import ExamCenter
from syllabus.models import SchoolClass, Subject, Topic
from questions.models import Question
from django.contrib.postgres.fields import ArrayField  # For storing multiple topic IDs

class GroupTest(models.Model):
    created_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True, related_name="group_tests_created")
    exam_datetime = models.DateTimeField()
    is_online = models.BooleanField()
    exam_center = models.ForeignKey(ExamCenter, on_delete=models.SET_NULL, null=True, blank=True, related_name="group_tests")
    difficulty_level = models.SmallIntegerField(null=True, blank=True)
    school_class = models.ForeignKey(SchoolClass, on_delete=models.CASCADE, null=True, blank=True, related_name="group_tests")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="group_tests")
    topics = ArrayField(models.IntegerField(), blank=True, null=True)  # Storing topic IDs
    duration_minutes = models.IntegerField()
    total_score = models.IntegerField(null=True, blank=True)
    total_questions = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Group Test ({self.subject.name}) - {self.exam_datetime}"


class GroupTestQuestion(models.Model):
    group_test = models.ForeignKey(GroupTest, on_delete=models.CASCADE, related_name="test_questions")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="group_test_questions")
    score = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"Q-{self.question.id} in Test-{self.group_test.id}"


class GroupTestStudent(models.Model):
    group_test = models.ForeignKey(GroupTest, on_delete=models.CASCADE, related_name="students")
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="group_tests_taken")
    score = models.IntegerField(null=True, blank=True)
    is_absent = models.BooleanField(default=False)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.student.username} - Test {self.group_test.id}"


class GroupTestStudentAnswer(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="test_answers")
    group_test_question = models.ForeignKey(GroupTestQuestion, on_delete=models.CASCADE, related_name="student_answers")
    answer_choice = models.TextField(null=True, blank=True)
    is_correct = models.BooleanField(default=False)
    is_skipped = models.BooleanField(default=False)

    def __str__(self):
        return f"Answer by {self.student.username} for Q-{self.group_test_question.question.id}"
