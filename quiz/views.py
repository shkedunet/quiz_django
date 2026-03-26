from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
import json
import re
from .forms import FileUploadForm
from .utils import parse_and_create_quiz
from .models import Quiz, Question, Choice, QuizAttempt, UserResponse

def home(request):
    return render(request, 'quiz/home.html')

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'quiz/register.html', {'form': form})

@staff_member_required
def upload_quiz(request):
    if request.method == 'POST':
        form = FileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                quiz = parse_and_create_quiz(
                    form.cleaned_data['file'],
                    form.cleaned_data['title'],
                    form.cleaned_data['category'],
                    form.cleaned_data['time_limit']
                )
                messages.success(request, f'Quiz "{quiz.title}" created successfully!')
                return redirect('home')
            except Exception as e:
                messages.error(request, f'Error processing file: {e}')
    else:
        form = FileUploadForm()
    return render(request, 'quiz/upload.html', {'form': form})

@login_required
def quiz_list(request):
    quizzes = Quiz.objects.all().order_by('-created_at')
    return render(request, 'quiz/quiz_list.html', {'quizzes': quizzes})

@login_required
def take_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    if request.method == 'POST':
        score = 0
        attempt = QuizAttempt.objects.create(user=request.user, quiz=quiz, score=0)
        
        for question in quiz.questions.all():
            selected_choice_id = request.POST.get(str(question.id))
            if selected_choice_id:
                choice = get_object_or_404(Choice, id=selected_choice_id)
                UserResponse.objects.create(attempt=attempt, question=question, selected_choice=choice)
                if choice.is_correct:
                    score += 1
            else:
                UserResponse.objects.create(attempt=attempt, question=question, selected_choice=None)
        
        attempt.score = score
        attempt.save()
        messages.success(request, f'Quiz submitted! You got {score} out of {quiz.questions.count()}.')
        return redirect('my_attempts')
        
    questions = quiz.questions.all()
    return render(request, 'quiz/take_quiz.html', {'quiz': quiz, 'questions': questions})

@login_required
def my_attempts(request):
    attempts = QuizAttempt.objects.filter(user=request.user).order_by('-attempted_at')
    return render(request, 'quiz/my_attempts.html', {'attempts': attempts})


def chatbot_response(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            msg = data.get('message', '').lower()
            
            # Simple rule-based logic
            if re.search(r'\b(hello|hi|hey)\b', msg):
                reply = "Hello! How can I assist you with your quizzes today?"
            elif re.search(r'\b(how to start|take a quiz)\b', msg):
                reply = "To take a quiz, go to 'Browse Quizzes' from the home page or navigation menu, and click 'Start Quiz' on any available quiz."
            elif re.search(r'\b(upload|add|create quiz)\b', msg):
                reply = "If you are an admin, click on 'Admin Panel' or 'Upload Quiz Data' on the home page. You can upload questions using a CSV or TXT file."
            elif re.search(r'\b(score|results|attempts|history)\b', msg):
                reply = "You can view your past attempts, scores, and performance by clicking 'My Attempts' on the home dashboard."
            elif re.search(r'\b(format|csv|txt)\b', msg):
                reply = "CSV files should have the format: Question, Option 1, Option 2, Option 3, Option 4, Correct Option (1-4). TXT files should be structured with Q:..., A)..., Answer:..."
            elif re.search(r'\b(time|timer)\b', msg):
                reply = "Each quiz has a specific time limit. The timer is displayed at the top. Once time runs out, your quiz is automatically submitted!"
            else:
                reply = "I'm a simple bot! You can ask me how to take a quiz, find results, upload files, or understand the CSV format."
                
            return JsonResponse({'reply': reply})
        except Exception as e:
            return JsonResponse({'reply': "Error processing your request."}, status=400)
    return JsonResponse({'error': 'Invalid request'}, status=400)
