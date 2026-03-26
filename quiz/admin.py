from django.contrib import admin
from .models import Category, Quiz, Question, Choice, QuizAttempt, UserResponse

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 3

class QuestionAdmin(admin.ModelAdmin):
    inlines = [ChoiceInline]
    list_display = ('text', 'quiz', 'question_type')
    list_filter = ('quiz', 'question_type')

class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'time_limit', 'created_at')
    list_filter = ('category',)

admin.site.register(Category)
admin.site.register(Quiz, QuizAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Choice)
admin.site.register(QuizAttempt)
admin.site.register(UserResponse)
