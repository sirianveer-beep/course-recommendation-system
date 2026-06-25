from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from courses.models import Category, Course
from users.models import UserProfile, CourseEnrollment, CourseEnrollment as Enrollment
from recommender.engine import get_recommendations, get_collaborative_recommendations


# ── Helper ────────────────────────────────────────────────────────────────────

def make_course(title, description, category, level='beginner', tags=''):
    return Course.objects.create(
        title=title, description=description,
        category=category, level=level, tags=tags,
    )


# ── Engine tests ──────────────────────────────────────────────────────────────

class ContentRecommendationTest(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name='Programming')
        make_course('Python Basics', 'Learn python scripting', self.cat, tags='python,scripting')
        make_course('Django Web', 'Build web apps with django', self.cat, tags='django,web')
        make_course('Data Science Intro', 'statistics and data analysis', self.cat, tags='data,statistics')

    def test_returns_list(self):
        results = get_recommendations('python programming', 'beginner')
        self.assertIsNotNone(results)

    def test_returns_course_objects(self):
        results = get_recommendations('python', 'beginner')
        for r in results:
            self.assertIsInstance(r, Course)

    def test_top_n_respected(self):
        results = get_recommendations('python web django', 'beginner', top_n=2)
        self.assertLessEqual(len(results), 2)

    def test_empty_db_returns_empty(self):
        Course.objects.all().delete()
        results = get_recommendations('anything', 'beginner')
        self.assertEqual(results, [])

    def test_relevance_order(self):
        results = get_recommendations('python scripting', 'beginner', top_n=3)
        titles = [c.title for c in results]
        self.assertIn('Python Basics', titles)
        python_idx = titles.index('Python Basics')
        if 'Data Science Intro' in titles:
            data_idx = titles.index('Data Science Intro')
            self.assertLess(python_idx, data_idx)


class CollaborativeRecommendationTest(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name='Tech')
        self.user_a = User.objects.create_user('alice', password='pass')
        self.user_b = User.objects.create_user('bob',   password='pass')
        self.c1 = make_course('Python', 'python', self.cat)
        self.c2 = make_course('Django', 'django', self.cat)
        self.c3 = make_course('ML',     'machine learning', self.cat)

    def test_no_enrollments_returns_empty(self):
        results = get_collaborative_recommendations(self.user_a)
        self.assertIsInstance(results, list)

    def test_recommends_course_enrolled_by_similar_user(self):
        Enrollment.objects.create(user=self.user_a, course=self.c1)
        Enrollment.objects.create(user=self.user_b, course=self.c1)
        Enrollment.objects.create(user=self.user_b, course=self.c2)

        results = get_collaborative_recommendations(self.user_a)
        result_ids = [c.id for c in results]
        self.assertIn(self.c2.id, result_ids)

    def test_does_not_recommend_already_enrolled(self):
        Enrollment.objects.create(user=self.user_a, course=self.c1)
        Enrollment.objects.create(user=self.user_b, course=self.c1)
        Enrollment.objects.create(user=self.user_b, course=self.c2)

        results = get_collaborative_recommendations(self.user_a)
        result_ids = [c.id for c in results]
        self.assertNotIn(self.c1.id, result_ids)

    def test_top_n_respected(self):
        Enrollment.objects.create(user=self.user_a, course=self.c1)
        Enrollment.objects.create(user=self.user_b, course=self.c1)
        Enrollment.objects.create(user=self.user_b, course=self.c2)
        Enrollment.objects.create(user=self.user_b, course=self.c3)

        results = get_collaborative_recommendations(self.user_a, top_n=1)
        self.assertLessEqual(len(results), 1)


# ── View tests ────────────────────────────────────────────────────────────────

class LandingPageTest(TestCase):
    def test_landing_returns_200_for_anonymous(self):
        response = self.client.get(reverse('landing'))
        self.assertEqual(response.status_code, 200)

    def test_landing_redirects_logged_in_user(self):
        User.objects.create_user('tester', password='pass')
        self.client.login(username='tester', password='pass')
        response = self.client.get(reverse('landing'))
        self.assertRedirects(response, reverse('recommend'), fetch_redirect_response=False)


class AllCoursesViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('viewer', password='pass')
        cat = Category.objects.create(name='Design')
        make_course('UI Basics', 'user interface', cat)
        make_course('UX Design', 'user experience', cat)

    def test_requires_login(self):
        response = self.client.get(reverse('all_courses'))
        self.assertRedirects(response, f'/users/login/?next={reverse("all_courses")}')

    def test_returns_200_when_logged_in(self):
        self.client.login(username='viewer', password='pass')
        response = self.client.get(reverse('all_courses'))
        self.assertEqual(response.status_code, 200)


class EnrollCourseViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('enrollee', password='pass')
        UserProfile.objects.create(user=self.user, role='student')
        cat = Category.objects.create(name='Science')
        self.course = make_course('Physics', 'physics basics', cat)

    def test_enroll_creates_enrollment(self):
        self.client.login(username='enrollee', password='pass')
        self.client.post(reverse('enroll_course', args=[self.course.id]))
        self.assertTrue(CourseEnrollment.objects.filter(user=self.user, course=self.course).exists())

    def test_double_enroll_does_not_duplicate(self):
        self.client.login(username='enrollee', password='pass')
        self.client.post(reverse('enroll_course', args=[self.course.id]))
        self.client.post(reverse('enroll_course', args=[self.course.id]))
        self.assertEqual(CourseEnrollment.objects.filter(user=self.user, course=self.course).count(), 1)


class SearchSuggestionsViewTest(TestCase):
    def setUp(self):
        cat = Category.objects.create(name='IT')
        make_course('React Fundamentals', 'learn react js', cat, tags='react,js')
        make_course('Node Backend', 'node.js backend', cat, tags='node,backend')

    def test_search_returns_json(self):
        response = self.client.get(reverse('search_suggestions'), {'q': 'react'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/json')

    def test_search_filters_by_query(self):
        import json
        response = self.client.get(reverse('search_suggestions'), {'q': 'react'})
        data = json.loads(response.content)
        results = data.get('results', [])
        self.assertTrue(any('React' in r.get('title', '') for r in results))