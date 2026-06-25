import django, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "course_recommender.settings")
django.setup()
from courses.models import Course
from django.contrib.auth.models import User
teacher = User.objects.get(username='freecodecamp_org')
print("Courses by freecodecamp_org:", Course.objects.filter(created_by=teacher).count())
