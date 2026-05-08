from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from users.models import NewsletterSubscriber
from courses.models import Course, BlogPost


class Command(BaseCommand):
    help = 'Send weekly newsletter to all subscribers'

    def handle(self, *args, **kwargs):
        subscribers = NewsletterSubscriber.objects.all()
        if not subscribers.exists():
            self.stdout.write('No subscribers found.')
            return

        top_courses = Course.objects.order_by('-rating')[:5]
        try:
            latest_posts = BlogPost.objects.filter(
                published=True).order_by('-created_at')[:3]
        except Exception:
            latest_posts = []

        courses_text = '\n'.join([
            f"  * {c.title} - {c.level} | Rating: {c.rating}/5"
            for c in top_courses
        ])

        posts_text = '\n'.join([
            f"  * {p.title}"
            for p in latest_posts
        ]) if latest_posts else '  No new posts this week.'

        sent = 0
        for sub in subscribers:
            message = f'''Hi {sub.name or 'Learner'}!

Here is your weekly CourseAI digest!

TOP COURSES THIS WEEK:
{courses_text}

LATEST BLOG POSTS:
{posts_text}

LEARNING TIP OF THE WEEK:
Consistency beats intensity! Even 30 minutes of learning daily
will take you further than a 5-hour session once a week.

Keep your learning streak going! Visit CourseAI to continue.

Happy Learning!
CourseAI Team
'''
            try:
                send_mail(
                    subject='Your Weekly CourseAI Digest',
                    message=message,
                    from_email='CourseAI <sirianveer@gmail.com>',
                    recipient_list=[sub.email],
                    fail_silently=False,
                )
                sent += 1
                self.stdout.write(f'Sent to: {sub.email}')
            except Exception as e:
                self.stdout.write(f'Failed for {sub.email}: {e}')

        self.stdout.write(f'\nDone! Sent to {sent} subscribers.')