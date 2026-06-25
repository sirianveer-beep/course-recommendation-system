import django, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "course_recommender.settings")
django.setup()
from courses.models import Course
from django.contrib.auth.models import User

teacher = User.objects.get(username='freecodecamp_org')
# Get courses not yet assigned to any teacher
unassigned = Course.objects.filter(created_by=None)
print("Unassigned courses:", unassigned.count())
for c in unassigned:
    c.created_by = teacher
    c.save()
print("Done - assigned", unassigned.count(), "courses to freecodecamp_org")
print("Total now:", Course.objects.filter(created_by=teacher).count())
