from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import render
import random
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import QuizAttempt, QuizAnswer
from .json_loader import load_questions
from .adaptive_logic import next_level
from .serializers import AnswerSerializer
from django.contrib.auth.decorators import login_required

@method_decorator(csrf_exempt, name='dispatch')
class StartQuizAPI(APIView):
    def post(self, request, topic):
        data = load_questions(topic)
        if not data:
            return Response({"error": "No questions found"}, status=400)

        request.session.pop("db_attempt_id", None)

        # Initialize session quiz
        request.session["quiz"] = {
            "data": data,
            "difficulty": "medium", 
            "max_level": "medium",       
            "score": 0,
            "answered_questions": [],   
            "subject": topic,
            "wrong_questions": [],     
            "is_retry": False           
        }
        request.session.modified = True
        return Response({"message": "started"})

class QuestionAPI(APIView):
    def get(self, request, subject):
        quiz = request.session.get("quiz")
        if not quiz or quiz.get("subject").upper() != subject.upper():
            return Response({"error": "Quiz not started"}, status=400)

        level = quiz.get("difficulty", "easy")
        answered = quiz.get("answered_questions", [])

        all_questions = quiz["data"].get(level, [])

        if not all_questions:
            for l in ["easy", "medium", "hard"]:
                if l in quiz["data"] and quiz["data"][l]:
                    level = l
                    all_questions = quiz["data"][l]
                    quiz["difficulty"] = level
                    request.session.modified = True
                    break

        remaining_questions = [q for q in all_questions if q["question"] not in answered]

        if not remaining_questions:
            levels = ["easy", "medium", "hard"]
            try:
                current_index = levels.index(level)
            except ValueError:
                current_index = 0

            next_question_found = False
            for next_index in range(current_index + 1, len(levels)):
                next_level_name = levels[next_index]
                next_questions = [
                    q for q in quiz["data"].get(next_level_name, [])
                    if q["question"] not in answered
                ]
                if next_questions:
                    quiz["difficulty"] = next_level_name
                    request.session.modified = True
                    q = random.choice(next_questions)
                    request.session["current_q"] = q
                    next_question_found = True
                    return Response({
                        "difficulty": next_level_name,
                        "question": q.get("question", "Unknown question"),
                        "options": q.get("options", []),
                        "correct": q.get("answer", ""),         
                        "explanation": q.get("explanation", "No explanation provided.")  
                    })

            if not next_question_found:
                return Response({"finished": True})

        q = random.choice(remaining_questions)
        request.session["current_q"] = q
        request.session.modified = True

        return Response({
            "difficulty": level,
            "question": q.get("question", "Unknown question"),
            "options": q.get("options", []),
            "correct": q.get("answer", ""),             
            "explanation": q.get("explanation", "No explanation provided.") 
        })


@method_decorator(csrf_exempt, name='dispatch')
class AnswerAPI(APIView):
    def post(self, request):
        quiz = request.session.get("quiz")
        current = request.session.get("current_q")
        if not quiz or not current:
            return Response({"error": "Quiz not started"}, status=400)

        serializer = AnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user_ans = serializer.validated_data.get("answer", "").strip()

        correct_answer = current.get("answer", "").strip()
        explanation = current.get("explanation", "No explanation provided.")  

        is_correct = user_ans.lower() == correct_answer.lower() if correct_answer else False

        if is_correct:
            quiz["score"] += 1
        else:
            quiz["wrong_questions"].append({
                "question": current.get("question", "Unknown question"),
                "selected": user_ans,
                "correct": correct_answer,
                "explanation": explanation
            })

        answered = quiz.get("answered_questions", [])
        if current.get("question") not in answered:
            answered.append(current.get("question", "Unknown question"))
            quiz["answered_questions"] = answered

        current_question_difficulty = quiz.get("difficulty", "medium")  

        quiz["difficulty"] = next_level(quiz.get("difficulty", "medium"), is_correct)
        levels = ["easy", "medium", "hard"]
        if levels.index(quiz["difficulty"]) > levels.index(quiz.get("max_level", "medium")):
            quiz["max_level"] = quiz["difficulty"]
        if "db_attempt_id" not in request.session:
            attempt = QuizAttempt.objects.create(
                user=request.user if request.user.is_authenticated else None,
                subject=quiz.get("subject", "Unknown"),
                score=0,
                total_questions=0,
                is_retry=quiz.get("is_retry", False)  
            )
            request.session["db_attempt_id"] = attempt.id
        else:
            attempt = QuizAttempt.objects.get(id=request.session["db_attempt_id"])

        QuizAnswer.objects.create(
            attempt=attempt,
            question_text=current.get("question", "Unknown question"),
            selected_answer=user_ans,
            correct_answer=correct_answer,
            is_correct=is_correct,
            difficulty=current_question_difficulty  
        )

        attempt.total_questions = len(quiz.get("answered_questions", []))
        attempt.score = quiz["score"]
        attempt.save()

        request.session["current_q"] = None
        request.session["quiz"] = quiz
        request.session.modified = True

        return Response({
            "selected": user_ans,
            "correct": correct_answer,
            "is_correct": is_correct,
            "question": current.get("question", "Unknown question"),
            "next_level": quiz["difficulty"],
            "score": quiz["score"],
            "explanation": "" if is_correct else explanation
        })


@method_decorator(csrf_exempt, name='dispatch')
class StartRetryAPI(APIView):
    def post(self, request, subject):
        data = load_questions(subject, file_type="EXTRA")

        if not data or all(len(v) == 0 for v in data.values()):
            return Response({"error": "No extra questions found"}, status=400)

        retry_data = {}
        for level in ["medium", "hard"]:
            if level in data and data[level]:
                retry_data[level] = [q.copy() for q in data[level]]

        if not retry_data:
            return Response({"error": "No medium/hard questions for retry"}, status=400)

        request.session.pop("db_attempt_id", None)

        request.session["quiz"] = {
            "data": retry_data,
            "difficulty": "medium",
            "max_level": "hard",
            "score": 0,
            "answered_questions": [],
            "subject": subject.upper(),
            "wrong_questions": [],
            "is_retry": True
        }
        request.session.modified = True
        return Response({"started": True})

def result_page(request):
    quiz = request.session.get("quiz", {})
    score = quiz.get("score", 0)
    total = len(quiz.get("answered_questions", []))
    wrong_questions = quiz.get("wrong_questions", [])
    subject = quiz.get("subject", "Quiz")
    

    return render(request, "quiz/result.html", {
        "subject": subject,
        "total": total,
        "correct": score,
        "wrong_questions": wrong_questions,  
        "show_retry": True 
    })
# def result_page(request):
#     quiz = request.session.get("quiz", {})
#     score = quiz.get("score", 0)
#     total = len(quiz.get("answered_questions", []))
#     wrong_questions = quiz.get("wrong_questions", [])
#     subject = quiz.get("subject", "Quiz")

#     original_attempts = QuizAttempt.objects.filter(
#         user=request.user,
#         subject=subject,
#         is_retry=False
#     )

#     show_retry = original_attempts.exists() 

#     return render(request, "quiz/result.html", {
#         "subject": subject,
#         "total": total,
#         "correct": score,
#         "wrong_questions": wrong_questions,
#         "show_retry": show_retry  
#     })

def question_page(request, subject):
    return render(request, "quiz/question.html", {"subject": subject})

class ResultAPI(APIView):
    def get(self, request):
        quiz = request.session.get("quiz")
        if not quiz:
            return Response({"error": "Quiz not started"}, status=400)
        return Response({
            "subject": quiz.get("subject"),
            "score": quiz.get("score", 0),
            "total": len(quiz.get("answered_questions", [])),
            "wrong_questions": quiz.get("wrong_questions", [])  
        })


def retry_page(request, subject):
    return render(request, 'quiz/retry.html', {'subject': subject})

