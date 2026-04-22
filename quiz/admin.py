from django.contrib import admin
from .models import QuizAttempt, QuizAnswer

class QuizAnswerInline(admin.TabularInline):
    model = QuizAnswer
    extra = 0
    fields = ('question_text', 'selected_answer', 'correct_answer', 'is_correct', 'difficulty') 
    readonly_fields = ('question_text', 'selected_answer', 'correct_answer', 'is_correct', 'difficulty')

class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'score', 'total_questions', 'date_taken')
    inlines = [QuizAnswerInline]


admin.site.register(QuizAttempt, QuizAttemptAdmin)

admin.site.site_header = "StudentAssessment Dashboard"
admin.site.site_title = "StudentAssessment Portal"
admin.site.index_title = "Manage Students & Quiz Data"
