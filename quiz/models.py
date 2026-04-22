from django.db import models
from django.contrib.auth.models import User

class QuizAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # optional
    subject = models.CharField(max_length=100)
    score = models.IntegerField(default=0)
    is_retry = models.BooleanField(default=False)
    total_questions = models.IntegerField(default=0)
    date_taken = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.subject} ({self.date_taken.strftime('%Y-%m-%d %H:%M')})"


class QuizAnswer(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]

    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name="answers")
    question_text = models.TextField()
    selected_answer = models.CharField(max_length=500)
    correct_answer = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='medium')
    explanation = models.TextField(blank=True, null=True) 

    def __str__(self):
        return f"{self.question_text[:50]}... - {'Correct' if self.is_correct else 'Wrong'}"
