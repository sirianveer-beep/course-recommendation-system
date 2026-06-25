from django.core.mail import send_mail
from django.conf import settings
from users.models import NewsletterSubscriber
from courses.models import Course

def send_weekly_newsletter():
    subscribers = NewsletterSubscriber.objects.filter(subscribed=True)
    top_courses = Course.objects.order_by('-rating')[:3]

    course_list = ""
    for course in top_courses:
        course_list += f"\n- {course.title} ({course.level}) - Rating: {course.rating}/5.0"

    for sub in subscribers:
        send_mail(
            subject='📚 Your Weekly CourseAI Newsletter',
            message=f'''
Hi {sub.name}! 👋

Here is your weekly update from CourseAI!

━━━━━━━━━━━━━━━━━━━━━
⭐ TOP COURSES THIS WEEK:
{course_list}

━━━━━━━━━━━━━━━━━━━━━
💡 TIP OF THE WEEK:
Code every day, even just 30 minutes!
Consistency beats intensity every time.

━━━━━━━━━━━━━━━━━━━━━
🏆 LEADERBOARD:
Login to CourseAI and check your rank!
Earn points by completing courses and quizzes.

━━━━━━━━━━━━━━━━━━━━━
Visit CourseAI: http://127.0.0.1:8000

Happy Learning!
CourseAI Team
            ''',
            from_email='sirianveer@gmail.com',
            recipient_list=[sub.email],
            fail_silently=True,
        )
    print(f"Newsletter sent to {subscribers.count()} subscribers!")
