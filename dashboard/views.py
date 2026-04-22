from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from quiz.models import QuizAttempt, QuizAnswer

@login_required
def dashboard_view(request):
    return render(request, 'dashboard/dashboard.html')

@login_required
def start_test(request):
    subjects = [
        "Mobile Programming",
        "Network Programming",
        "Advanced Java",
        "Distributed System",
        "Applied Economics"
    ]

    return render(request, 'dashboard/start_test.html', {
        'subjects': subjects
    })

@login_required
def progress_api(request):
    user = request.user

    original_attempts = QuizAttempt.objects.filter(user=user, is_retry=False).exclude(score=0, total_questions=0)
    retry_attempts = QuizAttempt.objects.filter(user=user, is_retry=True).exclude(score=0, total_questions=0)

    def calculate_progress(attempts):
        stats = {'easy': 0, 'medium': 0, 'hard': 0}
        totals = {'easy': 0, 'medium': 0, 'hard': 0}

        for attempt in attempts:
            answers = attempt.answers.all()
            for ans in answers:
                level = getattr(ans, 'difficulty', 'medium').lower()
                if level not in stats:
                    level = 'medium'
                if ans.is_correct is not None:
                    totals[level] += 1
                    if ans.is_correct:
                        stats[level] += 1

        percentages = {}
        for level in stats:
            if totals[level] > 0:
                percentages[level] = round((stats[level] / totals[level]) * 100)
        return percentages

    original_data = calculate_progress(original_attempts)
    retry_data = calculate_progress(retry_attempts)

    retry_data = {k: v for k, v in retry_data.items() if v > 0}

    latest_attempt = QuizAttempt.objects.filter(user=user).order_by('-id').first()
    subject_name = latest_attempt.subject if latest_attempt else ""

    return JsonResponse({
        "original": original_data,
        "retry": retry_data,
        "subject": subject_name
    })

@login_required
def progress_page(request):
    user = request.user
    subjects = [
        "Mobile Programming",
        "Network Programming",
        "Advanced Java",
        "Distributed System",
        "Applied Economics"
    ]

    user_progress = {}

    for subj in subjects:
        attempts = QuizAttempt.objects.filter(user=user, subject=subj).order_by('id')
        
        attempts_list = []

        for attempt in attempts:
            total_easy = total_medium = total_hard = 0
            correct_easy = correct_medium = correct_hard = 0

            for ans in attempt.answers.all():
                if ans.difficulty.lower() == 'easy':
                    total_easy += 1
                    if ans.is_correct:
                        correct_easy += 1
                elif ans.difficulty.lower() == 'medium':
                    total_medium += 1
                    if ans.is_correct:
                        correct_medium += 1
                elif ans.difficulty.lower() == 'hard':
                    total_hard += 1
                    if ans.is_correct:
                        correct_hard += 1

            # Calculate percentages safely
            easy_pct = int(correct_easy / total_easy * 100) if total_easy else 0
            medium_pct = int(correct_medium / total_medium * 100) if total_medium else 0
            hard_pct = int(correct_hard / total_hard * 100) if total_hard else 0

            attempts_list.append({
                'attempt_id': attempt.id,
                'is_retry': getattr(attempt, 'is_retry', False), 
                'easy': easy_pct,
                'medium': medium_pct,
                'hard': hard_pct,
                'score': attempt.score,
                'total_questions': attempt.total_questions
            })

        user_progress[subj] = attempts_list

    return render(request, 'dashboard/progress.html', {'user_progress': user_progress})
