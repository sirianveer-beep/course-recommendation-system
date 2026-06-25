from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Course, Lesson
from users.models import CourseEnrollment

@login_required
def course_lessons(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    lessons = course.lessons.all()
    enrolled = CourseEnrollment.objects.filter(
        user=request.user, course=course).exists()

    lesson_id = request.GET.get('lesson')
    current_lesson = None
    if lesson_id:
        current_lesson = get_object_or_404(Lesson, id=lesson_id, course=course)
    elif lessons.exists():
        current_lesson = lessons.first()

    return render(request, 'recommender/lessons.html', {
        'course': course,
        'lessons': lessons,
        'current_lesson': current_lesson,
        'enrolled': enrolled,
    })
