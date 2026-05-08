from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.db.models import Count, Avg
from users.models import UserProfile, CourseEnrollment, CourseProgress
from courses.models import Course
from django.conf import settings
import google.genai as genai

GEMINI_API_KEY = getattr(settings, "GEMINI_API_KEY", "")


def award_points(user, points, reason=''):
    from users.models import UserPoints, Notification
    up, _ = UserPoints.objects.get_or_create(user=user)
    up.points += points
    up.update_level()
    if reason:
        Notification.objects.create(
            user=user,
            message=f'+{points} points! {reason}',
            link='/leaderboard/'
        )


def create_notification(user, message, link=''):
    from users.models import Notification
    Notification.objects.create(user=user, message=message, link=link)


def send_sms(phone, message):
    try:
        from twilio.rest import Client
        from django.conf import settings
        if not phone or not settings.TWILIO_ACCOUNT_SID:
            return
        client = Client(settings.TWILIO_ACCOUNT_SID,
                        settings.TWILIO_AUTH_TOKEN)
        client.messages.create(
            body=message,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=phone
        )
    except Exception as e:
        print(f"SMS error: {e}")


def landing_page(request):
    if request.user.is_authenticated:
        return redirect('recommend')
    from courses.models import Category
    total_courses    = Course.objects.count()
    total_categories = Category.objects.count()
    featured_courses = Course.objects.order_by('-rating')[:3]
    return render(request, 'landing.html', {
        'total_courses':    total_courses,
        'total_categories': total_categories,
        'featured_courses': featured_courses,
    })


@login_required
def recommend_view(request):
    from .engine import get_recommendations, get_collaborative_recommendations
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        return redirect('edit_profile')

    content_recs  = get_recommendations(profile.interests, profile.skill_level)
    collab_recs   = get_collaborative_recommendations(request.user)
    enrolled_ids  = CourseEnrollment.objects.filter(
        user=request.user).values_list('course_id', flat=True)
    featured      = Course.objects.filter(is_featured=True).order_by('-rating')[:3]
    trending      = Course.objects.filter(is_trending=True).order_by('-rating')[:4]

    return render(request, 'recommender/recommend.html', {
        'content_recommendations': content_recs,
        'collab_recommendations':  collab_recs,
        'enrolled_ids': list(enrolled_ids),
        'profile':      profile,
        'featured':     featured,
        'trending':     trending,
    })


@login_required
def enroll_course(request, course_id):
    from django.core.mail import send_mail
    course = Course.objects.get(id=course_id)
    enrollment, created = CourseEnrollment.objects.get_or_create(
        user=request.user, course=course)
    if created:
        if request.user.email:
            send_mail(
                subject=f'Enrolled: {course.title}',
                message=(
                    f'Hi {request.user.username},\n\n'
                    f'You have successfully enrolled in "{course.title}".\n\n'
                    f'Category: {course.category}\n'
                    f'Level: {course.level}\n\n'
                    f'Happy Learning!\nCourseAI Team'
                ),
                from_email='noreply@courseai.com',
                recipient_list=[request.user.email],
                fail_silently=True,
            )
        create_notification(
            request.user,
            f'You enrolled in "{course.title}"!',
            link=f'/course/{course.id}/'
        )
        # Send SMS
        try:
            phone = request.user.userprofile.phone
            if phone:
                send_sms(phone,
                    f"Hi {request.user.username}! You enrolled in "
                    f'"{course.title}". Happy Learning! - CourseAI')
        except Exception:
            pass

    return redirect('recommend')


@login_required
def all_courses(request):
    from courses.models import Category
    query      = request.GET.get('q', '')
    category   = request.GET.get('category', '')
    level      = request.GET.get('level', '')
    min_rating = request.GET.get('rating', '')
    courses = Course.objects.select_related('category').all()
    if query:
        courses = courses.filter(title__icontains=query)
    if category:
        courses = courses.filter(category__name=category)
    if level:
        courses = courses.filter(level=level)
    if min_rating:
        courses = courses.filter(rating__gte=float(min_rating))
    categories = Category.objects.all()
    return render(request, 'recommender/courses.html', {
        'courses':           courses,
        'query':             query,
        'categories':        categories,
        'selected_category': category,
        'selected_level':    level,
        'selected_rating':   min_rating,
    })


@login_required
def course_detail(request, course_id):
    from users.models import CourseReview
    course      = Course.objects.get(id=course_id)
    reviews     = CourseReview.objects.filter(course=course).select_related('user')
    user_review = CourseReview.objects.filter(user=request.user, course=course).first()
    enrolled    = CourseEnrollment.objects.filter(user=request.user, course=course).exists()
    if request.method == 'POST' and enrolled:
        rating      = int(request.POST.get('rating', 5))
        review_text = request.POST.get('review', '')
        CourseReview.objects.update_or_create(
            user=request.user, course=course,
            defaults={'rating': rating, 'review': review_text}
        )
        avg = CourseReview.objects.filter(course=course).aggregate(avg=Avg('rating'))['avg']
        Course.objects.filter(id=course_id).update(rating=round(avg, 1))
        return redirect('course_detail', course_id=course_id)
    return render(request, 'recommender/course_detail.html', {
        'course':      course,
        'reviews':     reviews,
        'user_review': user_review,
        'enrolled':    enrolled,
    })


@login_required
def my_progress(request):
    enrollments = CourseEnrollment.objects.filter(
        user=request.user).select_related('course')
    progress_data = []
    for e in enrollments:
        cp, _ = CourseProgress.objects.get_or_create(
            user=request.user, course=e.course)
        progress_data.append({'course': e.course, 'progress': cp})
    completed = [p for p in progress_data if p['progress'].completed]
    return render(request, 'recommender/progress.html', {
        'progress_data': progress_data,
        'completed':     completed,
    })


@login_required
def update_progress(request, course_id):
    from django.utils import timezone
    if request.method == 'POST':
        progress = int(request.POST.get('progress', 0))
        cp, _ = CourseProgress.objects.get_or_create(
            user=request.user, course_id=course_id)
        cp.progress = progress
        if progress >= 100:
            cp.completed    = True
            cp.completed_at = timezone.now()
            create_notification(
                request.user,
                'You completed a course! Get your certificate.',
                link=f'/certificate/{course_id}/'
            )
        cp.save()
        from users.models import LearningStreak
        streak, _ = LearningStreak.objects.get_or_create(user=request.user)
        streak.update_streak()
        if streak.current_streak in [3, 7, 14, 30]:
            create_notification(
                request.user,
                f'🔥 {streak.current_streak}-day streak! Keep it up!',
                link='/progress/'
            )
    return redirect('my_progress')


@login_required
def certificate(request, course_id):
    course = Course.objects.get(id=course_id)
    cp = CourseProgress.objects.filter(
        user=request.user, course=course, completed=True).first()
    if not cp:
        return redirect('my_progress')
    return render(request, 'recommender/certificate.html', {
        'course':       course,
        'user':         request.user,
        'completed_at': cp.completed_at,
    })


@login_required
def user_analytics(request):
    from users.models import CourseReview
    enrollments   = CourseEnrollment.objects.filter(user=request.user)
    progress_list = CourseProgress.objects.filter(user=request.user)
    completed     = progress_list.filter(completed=True).count()
    in_progress   = progress_list.filter(completed=False, progress__gt=0).count()
    avg_progress  = progress_list.aggregate(avg=Avg('progress'))['avg'] or 0
    reviews_given = CourseReview.objects.filter(user=request.user).count()
    cat_data = (
        enrollments.values('course__category__name')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    return render(request, 'recommender/analytics.html', {
        'total_enrolled': enrollments.count(),
        'completed':      completed,
        'in_progress':    in_progress,
        'avg_progress':   round(avg_progress, 1),
        'reviews_given':  reviews_given,
        'cat_data':       list(cat_data),
    })


def chatbot_view(request):
    response_text = ""
    chat_history = request.session.get('chat_history', [])
    user_message = ""

    if request.method == "POST":
        user_message = request.POST.get("message", "").lower()
        if user_message:
            # Smart rule-based responses — no API needed
            if any(w in user_message for w in ['hello', 'hi', 'hey', 'hii']):
                response_text = "👋 Hello! I'm CourseAI Assistant. I can help you with courses, progress, certificates, quizzes, and more!"
            elif 'recommend' in user_message or 'suggest' in user_message:
                response_text = "🎯 Go to your Home page to see AI-powered recommendations! Update your profile interests for better suggestions."
            elif 'python' in user_message:
                response_text = "🐍 We have great Python courses! Check 'Python for Beginners' and 'Advanced Python Programming' in the Courses section."
            elif 'machine learning' in user_message or ' ml ' in user_message:
                response_text = "🤖 For ML courses, check 'Machine Learning A-Z' and 'Advanced Machine Learning' in our Data Science category!"
            elif 'certificate' in user_message:
                response_text = "🏆 Complete any course to 100% progress and your Certificate will be generated automatically! Visit /progress/ to track."
            elif 'enroll' in user_message:
                response_text = "📚 Click the Enroll button on any course page. You can browse all courses at /courses/"
            elif 'progress' in user_message:
                response_text = "📊 Visit /progress/ to update your learning progress using the slider. Reach 100% to earn your certificate!"
            elif 'quiz' in user_message:
                response_text = "📝 After completing a course, take the quiz to earn 50 bonus points! Go to Progress page and click Take Quiz."
            elif 'point' in user_message or 'leaderboard' in user_message:
                response_text = "🏆 Earn points: Enroll (+10), 50% progress (+25), Complete course (+100), Pass quiz (+50)! See /leaderboard/"
            elif 'streak' in user_message:
                response_text = "🔥 Update your progress daily to build a learning streak! Check your streak on the Progress page."
            elif 'bookmark' in user_message or 'wishlist' in user_message:
                response_text = "📦 Click the 🔖 bookmark button on any course to save it to your Wishlist at /wishlist/"
            elif 'blog' in user_message:
                response_text = "📝 Check our Blog at /blog/ for latest tips, announcements and learning resources!"
            elif 'contact' in user_message or 'help' in user_message or 'support' in user_message:
                response_text = "📬 Visit /contact/ for support or email us at support@courseai.com. We're here to help!"
            elif 'teacher' in user_message:
                response_text = "👨‍🏫 Teachers can create courses, manage students, and use AI Course Generator from the Teacher Dashboard!"
            elif 'dark' in user_message or 'mode' in user_message:
                response_text = "🌙 Click the moon button in the navbar to toggle Dark Mode! Your preference is saved automatically."
            elif 'login' in user_message or 'register' in user_message or 'signup' in user_message:
                response_text = "🔐 Visit /users/register/ to create an account or /users/login/ to sign in!"
            elif 'password' in user_message or 'forgot' in user_message:
                response_text = "🔑 Click 'Reset Password' in your profile dropdown or visit /password-reset/ to reset your password."
            elif any(w in user_message for w in ['bye', 'goodbye', 'thank']):
                response_text = "👋 Thank you for using CourseAI! Happy learning! Come back anytime. 🎓"
            elif 'course' in user_message:
                response_text = "📖 Browse all courses at /courses/. Filter by Category, Level, and Rating to find the perfect course!"
            else:
                response_text = "🤔 I can help you with: courses, enrollment, progress, certificates, quizzes, points, wishlist, and more! What would you like to know?"

            chat_history.append({'role': 'user', 'content': user_message})
            chat_history.append({'role': 'assistant', 'content': response_text})
            request.session['chat_history'] = chat_history[-20:]

    return render(request, 'recommender/chatbot.html', {
        'response':     response_text,
        'user_message': user_message,
        'chat_history': chat_history[:-2] if len(chat_history) >= 2 else [],
    })


@login_required
def notifications_view(request):
    from users.models import Notification
    notifications = Notification.objects.filter(user=request.user)
    notifications.update(is_read=True)
    return render(request, 'recommender/notifications.html', {
        'notifications': notifications,
    })


def blog_list(request):
    from courses.models import BlogPost
    posts = BlogPost.objects.filter(published=True).order_by('-created_at')
    return render(request, 'recommender/blog_list.html', {'posts': posts})


def blog_detail(request, post_id):
    from courses.models import BlogPost
    post = BlogPost.objects.get(id=post_id)
    return render(request, 'recommender/blog_detail.html', {'post': post})


def contact_view(request):
    submitted = False
    if request.method == 'POST':
        name    = request.POST.get('name', '')
        email   = request.POST.get('email', '')
        subject = request.POST.get('subject', '')
        message = request.POST.get('message', '')

        from django.core.mail import send_mail
        send_mail(
            subject=f'CourseAI Contact: {subject}',
            message=f'Name: {name}\nEmail: {email}\n\nMessage:\n{message}',
            from_email='sirianveer@gmail.com',
            recipient_list=['sirianveer@gmail.com'],
            fail_silently=True,
        )
        submitted = True
    return render(request, 'recommender/contact.html', {'submitted': submitted})


def leaderboard(request):
    from users.models import UserPoints
    top_users = (
        UserPoints.objects
        .select_related('user')
        .order_by('-points')[:20]
    )
    user_rank = None
    user_pts  = None
    if request.user.is_authenticated:
        try:
            user_pts  = UserPoints.objects.get(user=request.user)
            user_rank = list(
                UserPoints.objects.order_by('-points')
                .values_list('user_id', flat=True)
            ).index(request.user.id) + 1
        except UserPoints.DoesNotExist:
            pass
    return render(request, 'recommender/leaderboard.html', {
        'top_users': top_users,
        'user_rank': user_rank,
        'user_pts':  user_pts,
    })


@login_required
def take_quiz(request, course_id):
    from courses.models import Quiz, QuizResult
    from django.utils import timezone
    course = Course.objects.get(id=course_id)
    try:
        quiz = Quiz.objects.get(course=course)
    except Quiz.DoesNotExist:
        return render(request, 'recommender/no_quiz.html', {'course': course})

    questions = quiz.questions.all()
    if request.method == 'POST':
        total   = questions.count()
        correct = 0
        for q in questions:
            answer = request.POST.get(f'q_{q.id}', '')
            if answer == q.correct:
                correct += 1
        score  = int((correct / total) * 100) if total > 0 else 0
        passed = score >= quiz.pass_score
        QuizResult.objects.create(
            user=request.user, quiz=quiz,
            score=score, passed=passed
        )
        if passed:
            award_points(request.user, 50, 'Passed a quiz!')
            create_notification(
                request.user,
                f'You passed the quiz for "{course.title}" with {score}%!',
                link=f'/quiz/{course_id}/'
            )
            # Auto complete progress when quiz is passed
            cp, _ = CourseProgress.objects.get_or_create(
                user=request.user, course=course)
            cp.progress = 100
            cp.completed = True
            cp.completed_at = timezone.now()
            cp.save()
            # Update streak
            from users.models import LearningStreak
            streak, _ = LearningStreak.objects.get_or_create(user=request.user)
            streak.update_streak()
            create_notification(
                request.user,
                f'You completed "{course.title}"! Get your certificate.',
                link=f'/certificate/{course_id}/'
            )
        return render(request, 'recommender/quiz_result.html', {
            'course': course,
            'score':  score,
            'passed': passed,
            'correct': correct,
            'total':  total,
            'pass_score': quiz.pass_score,
        })

    return render(request, 'recommender/quiz.html', {
        'course':    course,
        'quiz':      quiz,
        'questions': questions,
    })


def public_profile(request, username):
    from django.contrib.auth.models import User
    from users.models import CourseEnrollment, CourseProgress, UserPoints
    profile_user = User.objects.get(username=username)
    try:
        profile    = profile_user.userprofile
    except Exception:
        profile    = None
    enrollments    = CourseEnrollment.objects.filter(user=profile_user).select_related('course')
    completed      = CourseProgress.objects.filter(user=profile_user, completed=True).count()
    try:
        points     = UserPoints.objects.get(user=profile_user)
    except Exception:
        points     = None
    return render(request, 'recommender/public_profile.html', {
        'profile_user': profile_user,
        'profile':      profile,
        'enrollments':  enrollments,
        'completed':    completed,
        'points':       points,
    })


@staff_member_required
def admin_dashboard(request):
    from users.models import CourseReview, Notification
    from courses.models import BlogPost
    total_users       = User.objects.count()
    total_courses     = Course.objects.count()
    total_enrollments = CourseEnrollment.objects.count()
    total_reviews     = CourseReview.objects.count()
    total_posts       = BlogPost.objects.count()
    recent_users      = User.objects.order_by('-date_joined')[:5]
    recent_enrollments = CourseEnrollment.objects.select_related(
        'user', 'course').order_by('-enrolled_at')[:5]
    top_courses = (
        CourseEnrollment.objects
        .values('course__title')
        .annotate(count=Count('id'))
        .order_by('-count')[:6]
    )
    cat_stats = (
        CourseEnrollment.objects
        .values('course__category__name')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    return render(request, 'recommender/dashboard.html', {
        'total_users':         total_users,
        'total_courses':       total_courses,
        'total_enrollments':   total_enrollments,
        'total_reviews':       total_reviews,
        'total_posts':         total_posts,
        'recent_users':        recent_users,
        'recent_enrollments':  recent_enrollments,
        'top_courses':         list(top_courses),
        'cat_stats':           list(cat_stats),
    })


def search_suggestions(request):
    from django.http import JsonResponse
    query = request.GET.get('q', '')
    if len(query) >= 2:
        courses = Course.objects.filter(
            title__icontains=query
        ).values('id', 'title', 'level')[:6]
        results = list(courses)
    else:
        results = []
    return JsonResponse({'results': results})


def newsletter_subscribe(request):
    success = False
    error   = ''
    if request.method == 'POST':
        from users.models import NewsletterSubscriber
        from django.core.mail import send_mail
        email = request.POST.get('email', '')
        name  = request.POST.get('name', '')
        if email:
            sub, created = NewsletterSubscriber.objects.get_or_create(
                email=email, defaults={'name': name})
            if created:
                success = True
                send_mail(
                    subject='🎓 Welcome to CourseAI Newsletter!',
                    message=f'''Hi {name}! 👋

Welcome to the CourseAI Weekly Newsletter!

You will receive every week:
📚 Top course recommendations
💡 Learning tips and tricks
🏆 Leaderboard highlights
📝 New blog posts and announcements

We're excited to have you on board!

Best Regards,
🎓 CourseAI Team''',
                    from_email='sirianveer@gmail.com',
                    recipient_list=[email],
                    fail_silently=True,
                )
            else:
                error = 'This email is already subscribed!'
    return render(request, 'recommender/newsletter.html', {
        'success': success,
        'error':   error,
    })


@login_required
def teacher_dashboard(request):
    try:
        profile = request.user.userprofile
        if not profile.is_teacher:
            return redirect('recommend')
    except Exception:
        return redirect('recommend')

    teacher_courses = Course.objects.filter(created_by=request.user)
    total_students  = CourseEnrollment.objects.filter(
        course__in=teacher_courses).values('user').distinct().count()
    total_enrollments = CourseEnrollment.objects.filter(
        course__in=teacher_courses).count()

    return render(request, 'recommender/teacher_dashboard.html', {
        'courses':           teacher_courses,
        'total_students':    total_students,
        'total_enrollments': total_enrollments,
    })


@login_required
def course_lessons(request, course_id):
    from courses.models import Lesson
    from django.utils import timezone
    course = Course.objects.get(id=course_id)
    lessons = Lesson.objects.filter(course=course).order_by('order')
    enrolled = CourseEnrollment.objects.filter(
        user=request.user, course=course).exists()

    lesson_id = request.GET.get('lesson')
    current_lesson = None
    if lesson_id:
        try:
            current_lesson = Lesson.objects.get(id=lesson_id, course=course)
        except Lesson.DoesNotExist:
            pass
    if not current_lesson and lessons.exists():
        current_lesson = lessons.first()

    # Auto update progress when lesson is clicked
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
                    create_notification(
                        request.user,
                        f'You completed "{course.title}"! Get your certificate.',
                        link=f'/certificate/{course_id}/'
                    )
                cp.save()
                from users.models import LearningStreak
                streak, _ = LearningStreak.objects.get_or_create(user=request.user)
                streak.update_streak()

    return render(request, 'recommender/lessons.html', {
        'course':         course,
        'lessons':        lessons,
        'current_lesson': current_lesson,
        'enrolled':       enrolled,
    })


@staff_member_required
def ai_course_generator(request):
    generated = None
    if request.method == 'POST':
        topic    = request.POST.get('topic', '')
        level    = request.POST.get('level', 'beginner')
        category = request.POST.get('category', '')

        import json as json_lib

        # ── Smart Template-Based Generator (No API needed) ──
        lesson_templates = {
            'beginner': [
                f"Introduction to {topic}",
                f"Setting Up Your Environment for {topic}",
                f"Core Concepts of {topic}",
                f"Basic Operations in {topic}",
                f"Working with {topic} — Hands On",
                f"Common Mistakes and How to Avoid Them in {topic}",
                f"Mini Project using {topic}",
            ],
            'intermediate': [
                f"Review of {topic} Fundamentals",
                f"Advanced Concepts in {topic}",
                f"Best Practices for {topic}",
                f"Real-World Applications of {topic}",
                f"Performance Optimization in {topic}",
                f"Integration with Other Technologies using {topic}",
                f"Capstone Project — {topic}",
            ],
            'advanced': [
                f"Deep Dive into {topic} Architecture",
                f"Advanced Patterns and Techniques in {topic}",
                f"Scalability and Performance in {topic}",
                f"Security Considerations in {topic}",
                f"Expert-Level {topic} Workflows",
                f"Research and Cutting-Edge Developments in {topic}",
                f"Industry-Grade Project using {topic}",
            ],
        }

        quiz_templates = [
            {
                "text": f"What is the primary purpose of {topic}?",
                "option_a": f"To manage databases",
                "option_b": f"To solve problems related to {topic}",
                "option_c": f"To design websites only",
                "option_d": f"None of the above",
                "correct": "b"
            },
            {
                "text": f"Which of the following is a key feature of {topic}?",
                "option_a": "Simplicity and readability",
                "option_b": "Complex syntax only",
                "option_c": "Limited functionality",
                "option_d": "No community support",
                "correct": "a"
            },
            {
                "text": f"Which level is this {topic} course designed for?",
                "option_a": "Expert only",
                "option_b": "Not for beginners",
                "option_c": level.capitalize(),
                "option_d": "All levels equally",
                "correct": "c"
            },
            {
                "text": f"What category does {topic} belong to in this platform?",
                "option_a": "Sports",
                "option_b": "Cooking",
                "option_c": category if category else "Technology",
                "option_d": "History",
                "correct": "c"
            },
            {
                "text": f"What should a student do after completing this {topic} course?",
                "option_a": "Stop learning",
                "option_b": "Practice with real projects",
                "option_c": "Avoid advanced topics",
                "option_d": "Delete all notes",
                "correct": "b"
            },
        ]

        lessons = [
            {
                "title": title,
                "description": f"In this lesson, students will learn about {title.lower()} with practical examples and exercises.",
                "duration": 30 + (i * 5)
            }
            for i, title in enumerate(lesson_templates.get(level, lesson_templates['beginner']))
        ]

        generated = {
            "title": f"{topic.title()} — {level.capitalize()} Course",
            "description": f"A comprehensive {level} level course on {topic} under the {category} category. This course covers all essential concepts from basics to hands-on projects, designed to help learners gain practical skills.",
            "tags": f"{topic.lower()}, {category.lower()}, {level}, online learning, courseai",
            "lessons": lessons,
            "quiz_questions": quiz_templates,
            "topic": topic,
            "level": level,
            "category": category,
        }
        request.session['generated_course'] = generated

    from courses.models import Category
    categories = Category.objects.all()
    return render(request, 'recommender/ai_generator.html', {
        'generated':  generated,
        'categories': categories,
    })


@staff_member_required
def save_generated_course(request):
    if request.method == 'POST':
        data = request.session.get('generated_course')
        if data and 'error' not in data:
            from courses.models import Category, Course, Lesson, Quiz, Question
            cat, _ = Category.objects.get_or_create(name=data.get('category', 'General'))
            course = Course.objects.create(
                title       = data['title'],
                description = data['description'],
                category    = cat,
                level       = data.get('level', 'beginner'),
                tags        = data.get('tags', ''),
                rating      = 0.0,
                created_by  = request.user,
            )
            for i, lesson in enumerate(data.get('lessons', []), 1):
                Lesson.objects.create(
                    course      = course,
                    title       = lesson['title'],
                    description = lesson.get('description', ''),
                    duration    = lesson.get('duration', 30),
                    order       = i,
                    video_url   = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
                )
            if data.get('quiz_questions'):
                quiz = Quiz.objects.create(
                    course     = course,
                    title      = f"{data['title']} Quiz",
                    pass_score = 70,
                )
                for q in data['quiz_questions']:
                    Question.objects.create(
                        quiz     = quiz,
                        text     = q['text'],
                        option_a = q['option_a'],
                        option_b = q['option_b'],
                        option_c = q['option_c'],
                        option_d = q['option_d'],
                        correct  = q['correct'],
                    )
            create_notification(
                request.user,
                f'Course "{course.title}" created successfully!',
                link=f'/course/{course.id}/'
            )
            return redirect('course_detail', course_id=course.id)
    return redirect('ai_course_generator')


@login_required
def toggle_bookmark(request, course_id):
    from users.models import CourseBookmark
    course       = Course.objects.get(id=course_id)
    bookmark, created = CourseBookmark.objects.get_or_create(
        user=request.user, course=course)
    if not created:
        bookmark.delete()
        create_notification(
            request.user,
            f'Removed "{course.title}" from wishlist.',
            link='/wishlist/'
        )
    else:
        create_notification(
            request.user,
            f'Added "{course.title}" to your wishlist! 📦',
            link='/wishlist/'
        )
    next_url = request.GET.get('next', 'wishlist')
    return redirect(next_url)


@login_required
def wishlist(request):
    from users.models import CourseBookmark
    bookmarks    = CourseBookmark.objects.filter(
        user=request.user).select_related('course', 'course__category')
    enrolled_ids = CourseEnrollment.objects.filter(
        user=request.user).values_list('course_id', flat=True)
    return render(request, 'recommender/wishlist.html', {
        'bookmarks':    bookmarks,
        'enrolled_ids': list(enrolled_ids),
    })


def related_courses(request, course_id):
    course  = Course.objects.get(id=course_id)
    related = Course.objects.filter(
        category=course.category
    ).exclude(id=course_id).order_by('-rating')[:4]
    return render(request, 'recommender/related_courses.html', {
        'course':  course,
        'related': related,
    })


@login_required
def course_discussion(request, course_id):
    from courses.models import CourseComment
    course   = Course.objects.get(id=course_id)
    comments = CourseComment.objects.filter(
        course=course, parent=None).select_related('user')
    enrolled = CourseEnrollment.objects.filter(
        user=request.user, course=course).exists()

    if request.method == 'POST' and enrolled:
        content   = request.POST.get('content', '').strip()
        parent_id = request.POST.get('parent_id')
        if content:
            parent = None
            if parent_id:
                try:
                    parent = CourseComment.objects.get(id=parent_id)
                except CourseComment.DoesNotExist:
                    pass
            CourseComment.objects.create(
                course=course,
                user=request.user,
                content=content,
                parent=parent
            )
            create_notification(
                request.user,
                f'You commented on "{course.title}"',
                link=f'/course/{course_id}/discussion/'
            )
            return redirect('course_discussion', course_id=course_id)

    return render(request, 'recommender/discussion.html', {
        'course':   course,
        'comments': comments,
        'enrolled': enrolled,
    })

@login_required
def admin_profile(request):
    from users.models import UserProfile
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if profile.role != 'admin' and not request.user.is_superuser:
        return redirect('recommend')
    return render(request, 'recommender/admin_profile.html', {
        'profile': profile,
        'user': request.user,
    })


@login_required
def update_admin_profile(request):
    from users.models import UserProfile
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if profile.role != 'admin' and not request.user.is_superuser:
        return redirect('recommend')
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()
        profile.phone = request.POST.get('phone', '')
        profile.avatar = request.POST.get('avatar', '')
        profile.bio = request.POST.get('bio', '')
        profile.save()
        create_notification(request.user, 'Admin profile updated successfully!', link='/admin-profile/')
    return redirect('admin_profile')