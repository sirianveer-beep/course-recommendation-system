from django.contrib import admin
from .models import UserProfile, CourseEnrollment, CourseProgress

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'skill_level']
    list_filter = ['role', 'skill_level']

@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'enrolled_at']
    list_filter = ['course']
    search_fields = ['user__username', 'course__title']

@admin.register(CourseProgress)
class CourseProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'progress', 'completed']
    list_filter = ['completed', 'course']