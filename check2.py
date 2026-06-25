import django, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "course_recommender.settings")
django.setup()
from courses.models import Course
from django.contrib.auth.models import User
teacher = User.objects.get(username='traversy_media')
print("created_by teacher:", Course.objects.filter(created_by=teacher).count())
print("Total courses:", Course.objects.count())
print("Sample created_by:", list(Course.objects.values_list('created_by__username', flat=True)[:5]))
