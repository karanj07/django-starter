from django.db import models
from accounts.models import CustomUser  # Importing CustomUser
from exam_venues.models import ExamVenue  # Importing ExamVenue model
from questions.models import Class, Subject, Question, Topic  # Importing required models from the questions app
#from donors.models import DonorWalletActivity  # Importing DonorWalletActivity model
from ngos.models import NGOCause  # Importing NGOCause model

class GroupTest(models.Model):
    prime_student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="prime_tests")
    exam_datetime = models.DateTimeField()
    is_online = models.BooleanField()
    exam_center = models.ForeignKey(ExamVenue, on_delete=models.SET_NULL, null=True, blank=True, related_name="group_tests")
    difficulty_level = models.SmallIntegerField(null=True, blank=True)
    max_fund_limit = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    class_associated = models.ForeignKey(Class, on_delete=models.CASCADE, related_name="group_tests")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="group_tests")
    duration_minutes = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Test by {self.prime_student.username} on {self.exam_datetime}"


class GroupTestQuestion(models.Model):
    group_test = models.ForeignKey(GroupTest, on_delete=models.CASCADE, related_name="test_questions")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="group_tests")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class GroupTestStudent(models.Model):
    group_test = models.ForeignKey(GroupTest, on_delete=models.CASCADE, related_name="students")
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="group_tests")
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    questions_attempted = models.IntegerField(null=True, blank=True)
    did_attend = models.BooleanField(default=False)
    entry_time = models.DateTimeField(null=True, blank=True)
    exit_time = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class GroupTestTopic(models.Model):
    group_test = models.ForeignKey(GroupTest, on_delete=models.CASCADE, related_name="test_topics")
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="group_tests")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class GroupTestDonation(models.Model):
    group_test = models.ForeignKey(GroupTest, on_delete=models.CASCADE, related_name="donations")
#    donor_wallet_activity = models.ForeignKey(DonorWalletActivity, on_delete=models.CASCADE, related_name="test_donations")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class StudentReportCard(models.Model):
    group_test = models.ForeignKey(GroupTest, on_delete=models.CASCADE, related_name="report_cards")
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="report_cards")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="report_cards")
    answer_value = models.TextField(null=True, blank=True)
    is_correct = models.BooleanField(default=False)
    is_attempted = models.BooleanField(default=False)
    attempt_time = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class GroupTestNGO(models.Model):
    group_test = models.ForeignKey(GroupTest, on_delete=models.CASCADE, related_name="ngos")
    ngo_cause = models.ForeignKey(NGOCause, on_delete=models.CASCADE, related_name="group_tests")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
