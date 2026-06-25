import django, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "course_recommender.settings")
django.setup()
from courses.models import Course
from users.models import CourseEnrollment
from django.contrib.auth.models import User
t = User.objects.get(username='freecodecamp_org')
courses = Course.objects.filter(created_by=t)
enrollments = CourseEnrollment.objects.filter(course__in=courses)
print("Courses:", courses.count())
print("Enrollments:", enrollments.count())
print("Students:", enrollments.values("user").distinct().count())
