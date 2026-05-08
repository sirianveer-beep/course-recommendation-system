# courses/admin.py
from django.contrib import admin
from .models import Course, Lesson, Category, BlogPost, Quiz, Question, QuizResult, CourseComment, Enrollment
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']

class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 3
    fields = ['order', 'title', 'video_url', 'duration', 'description']

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'level', 'rating', 'is_featured', 'is_trending']
    list_filter = ['category', 'level', 'is_featured', 'is_trending']
    search_fields = ['title', 'description']
    inlines = [LessonInline]

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'order', 'duration']
    list_filter = ['course']
    search_fields = ['title']

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'published', 'created_at']
    list_filter = ['published']
    search_fields = ['title']

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'pass_score']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'quiz', 'correct']
    list_filter = ['quiz']

@admin.register(QuizResult)
class QuizResultAdmin(admin.ModelAdmin):
    list_display = ['user', 'quiz', 'score', 'passed', 'taken_at']
    list_filter = ['passed']

@admin.register(CourseComment)
class CourseCommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'created_at', 'likes']
    list_filter = ['course']

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'enrolled_at']
    list_filter = ['course']
    search_fields = ['user__username', 'course__title']