from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from .models import Course, Lesson
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Course, Enrollment  # ← make sure Enrollment is imported

@login_required
def teacher_dashboard(request):
    teacher = request.user

    # All courses created by this teacher
    courses = Course.objects.filter(created_by=teacher)

    # All enrollments across teacher's courses
    enrollments = Enrollment.objects.filter(course__in=courses)

    # Unique students enrolled in any of teacher's courses
    total_students = enrollments.values('user').distinct().count()

    context = {
        'courses': courses,
        'total_students': total_students,
        'total_enrollments': enrollments.count(),
    }
    return render(request, 'teacher/dashboard.html', context)

def course_lessons(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    lessons = course.lessons.all()

    lesson_id = request.GET.get('lesson')
    if lesson_id:
        current_lesson = get_object_or_404(Lesson, id=lesson_id, course=course)
    else:
        current_lesson = lessons.first()

    # Auto update progress when lesson is viewed
    if request.user.is_authenticated:
        from users.models import CourseProgress, CourseEnrollment
        enrolled = CourseEnrollment.objects.filter(
            user=request.user, course=course).exists()
        if enrolled and current_lesson:
            total_lessons = lessons.count()
            if total_lessons > 0:
                lessons_list = list(lessons)
                if current_lesson in lessons_list:
                    lesson_number = lessons_list.index(current_lesson) + 1
                else:
                    lesson_number = 1
                progress_pct = int((lesson_number / total_lessons) * 100)
                cp, _ = CourseProgress.objects.get_or_create(
                    user=request.user, course=course)
                if progress_pct > cp.progress:
                    cp.progress = progress_pct
                    if progress_pct >= 100:
                        cp.completed = True
                        cp.completed_at = timezone.now()
                    cp.save()

    return render(request, 'courses/lessons.html', {
        'course': course,
        'lessons': lessons,
        'current_lesson': current_lesson,
    })

