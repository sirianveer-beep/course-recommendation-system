from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import UserProfile, UserPoints, LearningStreak
import datetime


# ── Model Tests ───────────────────────────────────────────────────────────────

class UserProfileModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('testuser', password='pass')
        self.profile = UserProfile.objects.create(user=self.user, role='student')

    def test_str(self):
        self.assertIn('testuser', str(self.profile))

    def test_is_student(self):
        self.assertTrue(self.profile.is_student)
        self.assertFalse(self.profile.is_teacher)
        self.assertFalse(self.profile.is_admin)

    def test_is_teacher(self):
        self.profile.role = 'teacher'
        self.assertTrue(self.profile.is_teacher)

    def test_is_admin(self):
        self.profile.role = 'admin'
        self.assertTrue(self.profile.is_admin)


class UserPointsModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('pointsuser', password='pass')
        self.pts = UserPoints.objects.create(user=self.user, points=0)

    def test_beginner_level(self):
        self.pts.points = 10
        self.pts.update_level()
        self.assertEqual(self.pts.level, 'Beginner')

    def test_beginner_plus_level(self):
        self.pts.points = 50
        self.pts.update_level()
        self.assertEqual(self.pts.level, 'Beginner+')

    def test_intermediate_level(self):
        self.pts.points = 200
        self.pts.update_level()
        self.assertEqual(self.pts.level, 'Intermediate')

    def test_advanced_level(self):
        self.pts.points = 500
        self.pts.update_level()
        self.assertEqual(self.pts.level, 'Advanced')

    def test_expert_level(self):
        self.pts.points = 1000
        self.pts.update_level()
        self.assertEqual(self.pts.level, 'Expert')


class LearningStreakModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('streakuser', password='pass')
        self.streak = LearningStreak.objects.create(user=self.user)

    def test_first_activity_starts_streak(self):
        self.streak.update_streak()
        self.assertEqual(self.streak.current_streak, 1)

    def test_same_day_does_not_increment(self):
        self.streak.update_streak()
        self.streak.update_streak()
        self.assertEqual(self.streak.current_streak, 1)

    def test_consecutive_day_increments(self):
        from django.utils import timezone
        self.streak.last_activity = timezone.now().date() - datetime.timedelta(days=1)
        self.streak.current_streak = 3
        self.streak.save()
        self.streak.update_streak()
        self.assertEqual(self.streak.current_streak, 4)

    def test_gap_resets_streak(self):
        from django.utils import timezone
        self.streak.last_activity = timezone.now().date() - datetime.timedelta(days=3)
        self.streak.current_streak = 5
        self.streak.save()
        self.streak.update_streak()
        self.assertEqual(self.streak.current_streak, 1)

    def test_longest_streak_updated(self):
        from django.utils import timezone
        self.streak.last_activity = timezone.now().date() - datetime.timedelta(days=1)
        self.streak.current_streak = 10
        self.streak.longest_streak = 10
        self.streak.save()
        self.streak.update_streak()
        self.assertEqual(self.streak.longest_streak, 11)


# ── View Tests ────────────────────────────────────────────────────────────────

class RegisterViewTest(TestCase):
    def test_register_page_loads(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)

    def test_register_creates_user(self):
        self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
            'role': 'student',
        })
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_creates_profile(self):
        self.client.post(reverse('register'), {
            'username': 'newuser2',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
            'role': 'teacher',
        })
        user = User.objects.get(username='newuser2')
        self.assertTrue(UserProfile.objects.filter(user=user).exists())

    def test_register_teacher_role(self):
        self.client.post(reverse('register'), {
            'username': 'teacheruser',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
            'role': 'teacher',
        })
        user = User.objects.get(username='teacheruser')
        profile = UserProfile.objects.get(user=user)
        self.assertEqual(profile.role, 'teacher')

    def test_invalid_register_shows_form(self):
        response = self.client.post(reverse('register'), {
            'username': 'u',
            'password1': 'pass',
            'password2': 'different',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='u').exists())


class LoginViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('loginuser', password='TestPass123!')

    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_valid_login_redirects(self):
        response = self.client.post(reverse('login'), {
            'username': 'loginuser',
            'password': 'TestPass123!',
        })
        self.assertRedirects(response, reverse('recommend'), fetch_redirect_response=False)

    def test_invalid_login_shows_form(self):
        response = self.client.post(reverse('login'), {
            'username': 'loginuser',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200)

    def test_logout_redirects(self):
        self.client.login(username='loginuser', password='TestPass123!')
        response = self.client.get(reverse('logout'))
        self.assertRedirects(response, reverse('login'))


class EditProfileViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('profileuser', password='TestPass123!')
        self.profile = UserProfile.objects.create(user=self.user, role='student')

    def test_profile_requires_login(self):
        response = self.client.get(reverse('edit_profile'))
        self.assertRedirects(response, f'/users/login/?next={reverse("edit_profile")}')

    def test_profile_page_loads_for_student(self):
        self.client.login(username='profileuser', password='TestPass123!')
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 200)

    def test_profile_update_saves(self):
        self.client.login(username='profileuser', password='TestPass123!')
        self.client.post(reverse('edit_profile'), {
            'interests': 'python, django',
            'skill_level': 'intermediate',
            'bio': 'I love coding',
            'avatar': '',
            'phone': '',
            'email': '',
        })
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.interests, 'python, django')

    def test_teacher_gets_teacher_template(self):
        self.profile.role = 'teacher'
        self.profile.save()
        self.client.login(username='profileuser', password='TestPass123!')
        response = self.client.get(reverse('edit_profile'))
        self.assertTemplateUsed(response, 'users/teacher_profile.html')
        