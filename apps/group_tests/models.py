from django.db import models
from apps.accounts.models import CustomUser
from apps.exam_centers.models import ExamCenter
from apps.syllabus.models import SchoolClass, Subject, Topic
from apps.questions.models import Question


class GroupTest(models.Model):
    created_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True, related_name="group_tests_created")
    exam_datetime = models.DateTimeField()
    is_online = models.BooleanField()
    exam_center = models.ForeignKey(ExamCenter, on_delete=models.SET_NULL, null=True, blank=True, related_name="group_tests")
    difficulty_level = models.SmallIntegerField(null=True, blank=True)
    school_class = models.ForeignKey(SchoolClass, on_delete=models.CASCADE, null=True, blank=True, related_name="group_tests")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="group_tests")
    duration_minutes = models.IntegerField(default=60)
    total_score = models.IntegerField(default=100)
    total_questions = models.IntegerField(default=20)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Group Test ({self.subject.name}) - {self.exam_datetime}"


class GroupTestTopic(models.Model):
    group_test = models.ForeignKey(GroupTest, on_delete=models.CASCADE, related_name="test_topics")
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="group_tests")

    class Meta:
        unique_together = ('group_test', 'topic')  # Prevent duplicate entries

    def __str__(self):
        return f"Test-{self.group_test.id} | Topic-{self.topic.name}"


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
