import django, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "course_recommender.settings")
django.setup()
from courses.models import Course
from users.models import CourseEnrollment
from django.contrib.auth.models import User
teacher = User.objects.filter(username='traversy_media').first()
print("Teacher:", teacher)
print("Courses:", Course.objects.filter(created_by=teacher).count())
enroll = CourseEnrollment.objects.filter(course__in=Course.objects.filter(created_by=teacher))
print("Enrollments:", enroll.count())
print("Students:", enroll.values("user").distinct().count())
