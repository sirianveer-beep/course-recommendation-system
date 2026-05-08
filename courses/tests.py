from django.test import TestCase
from django.contrib.auth.models import User
from courses.models import Category, Course, Lesson, Enrollment, Quiz, Question, QuizResult


class CategoryModelTest(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name='Programming')

    def test_str(self):
        self.assertEqual(str(self.cat), 'Programming')


class CourseModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('teacher', password='pass')
        self.cat  = Category.objects.create(name='Data Science')
        self.course = Course.objects.create(
            title='Intro to Python',
            description='Learn Python basics.',
            category=self.cat,
            level='beginner',
            tags='python,basics',
            rating=4.5,
            created_by=self.user,
        )

    def test_str(self):
        self.assertEqual(str(self.course), 'Intro to Python')

    def test_default_flags(self):
        self.assertFalse(self.course.is_featured)
        self.assertFalse(self.course.is_trending)

    def test_default_rating(self):
        course = Course.objects.create(
            title='Empty', description='desc', category=self.cat, level='beginner'
        )
        self.assertEqual(course.rating, 0.0)


class LessonModelTest(TestCase):
    def setUp(self):
        cat = Category.objects.create(name='Web')
        self.course = Course.objects.create(
            title='Django', description='desc', category=cat, level='intermediate'
        )
        self.lesson = Lesson.objects.create(
            course=self.course,
            title='Views',
            video_url='https://www.youtube.com/watch?v=abc123',
            order=1,
            duration=20,
        )

    def test_str(self):
        self.assertIn('Django', str(self.lesson))
        self.assertIn('Views', str(self.lesson))

    def test_embed_url_watch(self):
        embed = self.lesson.get_embed_url()
        self.assertEqual(embed, 'https://www.youtube.com/embed/abc123')

    def test_embed_url_short(self):
        self.lesson.video_url = 'https://youtu.be/xyz789'
        embed = self.lesson.get_embed_url()
        self.assertEqual(embed, 'https://www.youtube.com/embed/xyz789')

    def test_embed_url_passthrough(self):
        self.lesson.video_url = 'https://vimeo.com/123'
        self.assertEqual(self.lesson.get_embed_url(), 'https://vimeo.com/123')

    def test_ordering(self):
        Lesson.objects.create(course=self.course, title='Models', order=0, duration=10)
        lessons = list(Lesson.objects.filter(course=self.course))
        self.assertEqual(lessons[0].title, 'Models')


class EnrollmentModelTest(TestCase):
    def setUp(self):
        self.user   = User.objects.create_user('student', password='pass')
        cat         = Category.objects.create(name='AI')
        self.course = Course.objects.create(
            title='ML Basics', description='desc', category=cat, level='beginner'
        )

    def test_enrollment_created(self):
        e = Enrollment.objects.create(user=self.user, course=self.course)
        self.assertEqual(e.progress, 0.0)

    def test_unique_enrollment(self):
        Enrollment.objects.create(user=self.user, course=self.course)
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Enrollment.objects.create(user=self.user, course=self.course)

    def test_str(self):
        e = Enrollment.objects.create(user=self.user, course=self.course)
        self.assertIn('student', str(e))
        self.assertIn('ML Basics', str(e))


class QuizModelTest(TestCase):
    def setUp(self):
        cat = Category.objects.create(name='Math')
        self.course = Course.objects.create(
            title='Algebra', description='desc', category=cat, level='intermediate'
        )
        self.quiz = Quiz.objects.create(course=self.course, title='Algebra Quiz', pass_score=70)

    def test_str(self):
        self.assertIn('Algebra', str(self.quiz))

    def test_question_added(self):
        q = Question.objects.create(
            quiz=self.quiz,
            text='What is 2+2?',
            option_a='3', option_b='4', option_c='5', option_d='6',
            correct='b',
        )
        self.assertEqual(self.quiz.questions.count(), 1)
        self.assertEqual(q.correct, 'b')

    def test_quiz_result(self):
        user = User.objects.create_user('quizuser', password='pass')
        result = QuizResult.objects.create(user=user, quiz=self.quiz, score=80, passed=True)
        self.assertTrue(result.passed)
        self.assertIn('quizuser', str(result))
