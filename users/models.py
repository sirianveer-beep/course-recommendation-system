from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),
        ('admin', 'Admin'),
    ]
    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    user            = models.OneToOneField(User, on_delete=models.CASCADE)
    role            = models.CharField(max_length=20, choices=ROLE_CHOICES,
                                       default='student')
    interests       = models.CharField(max_length=300, blank=True,
                                       help_text="Comma-separated interests")
    skill_level     = models.CharField(max_length=20, choices=LEVEL_CHOICES,
                                       default='beginner')
    bio             = models.TextField(blank=True)
    avatar          = models.URLField(blank=True,
                                      help_text="Profile picture URL")
    phone           = models.CharField(max_length=15, blank=True,
                                       help_text="With country code e.g. +919876543210")
    designation     = models.CharField(max_length=100, blank=True, help_text="e.g. Senior Professor")
    department      = models.CharField(max_length=100, blank=True, help_text="e.g. Computer Science")
    experience      = models.IntegerField(default=0, help_text="Years of experience")
    expertise       = models.CharField(max_length=300, blank=True, help_text="e.g. Python, ML, Django")
    linkedin        = models.URLField(blank=True, help_text="LinkedIn profile URL")
    otp_secret      = models.CharField(max_length=32, blank=True)
    is_2fa_enabled  = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} ({self.role})"

    @property
    def is_teacher(self):
        return self.role == 'teacher'

    @property
    def is_student(self):
        return self.role == 'student'

    @property
    def is_admin(self):
        return self.role == 'admin'


class CourseEnrollment(models.Model):
    user        = models.ForeignKey(User, on_delete=models.CASCADE)
    course      = models.ForeignKey('courses.Course', on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    rating      = models.IntegerField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'course')

    def __str__(self):
        return f"{self.user.username} - {self.course.title}"


class CourseProgress(models.Model):
    user         = models.ForeignKey(User, on_delete=models.CASCADE)
    course       = models.ForeignKey('courses.Course', on_delete=models.CASCADE)
    progress     = models.IntegerField(default=0)
    completed    = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'course')

    def __str__(self):
        return f"{self.user.username} - {self.course.title} ({self.progress}%)"


class CourseReview(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE)
    course     = models.ForeignKey('courses.Course', on_delete=models.CASCADE)
    rating     = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    review     = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'course')

    def __str__(self):
        return f"{self.user.username} - {self.course.title} ({self.rating}★)"


class Notification(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE)
    message    = models.CharField(max_length=300)
    link       = models.CharField(max_length=200, blank=True)
    is_read    = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.message}"


class UserPoints(models.Model):
    user       = models.OneToOneField(User, on_delete=models.CASCADE)
    points     = models.IntegerField(default=0)
    level      = models.CharField(max_length=50, default='Beginner')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}: {self.points} pts"

    def update_level(self):
        if self.points >= 1000:
            self.level = 'Expert'
        elif self.points >= 500:
            self.level = 'Advanced'
        elif self.points >= 200:
            self.level = 'Intermediate'
        elif self.points >= 50:
            self.level = 'Beginner+'
        else:
            self.level = 'Beginner'
        self.save()


class NewsletterSubscriber(models.Model):
    email      = models.EmailField(unique=True)
    name       = models.CharField(max_length=100, blank=True)
    subscribed = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


class CourseBookmark(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE)
    course     = models.ForeignKey('courses.Course', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'course')
        ordering        = ['-created_at']

    def __str__(self):
        return f"{self.user.username} → {self.course.title}"


class LearningStreak(models.Model):
    user           = models.OneToOneField(User, on_delete=models.CASCADE)
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    last_activity  = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username}: {self.current_streak} days"

    def update_streak(self):
        from django.utils import timezone
        today = timezone.now().date()
        if self.last_activity is None:
            self.current_streak = 1
        elif self.last_activity == today:
            return
        elif (today - self.last_activity).days == 1:
            self.current_streak += 1
        else:
            self.current_streak = 1
        self.last_activity = today
        if self.current_streak > self.longest_streak:
            self.longest_streak = self.current_streak
        self.save()
