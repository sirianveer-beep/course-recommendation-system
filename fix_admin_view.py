with open('recommender/views.py', 'r', encoding='utf-8') as f:
    content = f.read()

old = "    return render(request, 'recommender/dashboard.html', {\n        'total_users':         total_users,\n        'total_courses':       total_courses,\n        'total_enrollments':   total_enrollments,\n        'total_reviews':       total_reviews,\n        'total_posts':         total_posts,\n        'recent_users':        recent_users,\n        'recent_enrollments':  recent_enrollments,\n        'top_courses':         list(top_courses),\n        'cat_stats':           list(cat_stats),\n    })"

new = "    from users.models import CourseReview\n    all_users = User.objects.order_by('-date_joined')\n    all_courses_list = Course.objects.all()\n    all_enrollments_list = CourseEnrollment.objects.select_related('user','course').order_by('-enrolled_at')\n    all_reviews_list = CourseReview.objects.select_related('user','course').order_by('-id')\n    return render(request, 'recommender/dashboard.html', {\n        'total_users':         total_users,\n        'total_courses':       total_courses,\n        'total_enrollments':   total_enrollments,\n        'total_reviews':       total_reviews,\n        'total_posts':         total_posts,\n        'recent_users':        recent_users,\n        'recent_enrollments':  recent_enrollments,\n        'top_courses':         list(top_courses),\n        'cat_stats':           list(cat_stats),\n        'all_users':           all_users,\n        'all_courses_list':    all_courses_list,\n        'all_enrollments_list': all_enrollments_list,\n        'all_reviews_list':    all_reviews_list,\n    })"

print("Found:", old in content)
if old in content:
    content = content.replace(old, new, 1)
    with open('recommender/views.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("View Done!")
