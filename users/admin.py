from django.contrib import admin
from .models import (
    UserProfile, CourseEnrollment, CourseProgress,
    CourseReview, CourseBookmark, UserPoints,
    LearningStreak, Notification, NewsletterSubscriber
)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'skill_level']
    list_filter = ['role', 'skill_level']
    search_fields = ['user__username', 'user__email']


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'enrolled_at', 'rating']
    list_filter = ['course']
    search_fields = ['user__username', 'course__title']


@admin.register(CourseProgress)
class CourseProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'progress', 'completed', 'completed_at']
    list_filter = ['completed', 'course']
    search_fields = ['user__username', 'course__title']


@admin.register(CourseReview)
class CourseReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'rating', 'created_at']
    list_filter = ['rating', 'course']
    search_fields = ['user__username', 'course__title']


@admin.register(CourseBookmark)
class CourseBookmarkAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'created_at']
    list_filter = ['course']
    search_fields = ['user__username', 'course__title']


@admin.register(UserPoints)
class UserPointsAdmin(admin.ModelAdmin):
    list_display = ['user', 'points', 'level']
    list_filter = ['level']
    search_fields = ['user__username']
    ordering = ['-points']


@admin.register(LearningStreak)
class LearningStreakAdmin(admin.ModelAdmin):
    list_display = ['user', 'current_streak', 'longest_streak', 'last_activity']
    search_fields = ['user__username']
    ordering = ['-current_streak']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'message', 'is_read', 'created_at']
    list_filter = ['is_read']
    search_fields = ['user__username', 'message']


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ['email', 'name']
    search_fields = ['email', 'name']
