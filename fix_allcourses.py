with open('recommender/views.py', 'r', encoding='utf-8') as f:
    content = f.read()
content = content.replace(
    "    return render(request, 'recommender/teacher_dashboard.html', {\n        'courses':           teacher_courses,\n        'total_students':    total_students,\n        'total_enrollments': total_enrollments,\n        'enrollments':       enrollments,\n    })",
    "    all_courses = Course.objects.filter(created_by=request.user)\n    return render(request, 'recommender/teacher_dashboard.html', {\n        'courses':           teacher_courses,\n        'all_courses':       all_courses,\n        'total_students':    total_students,\n        'total_enrollments': total_enrollments,\n        'enrollments':       enrollments,\n    })"
)
with open('recommender/views.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done')
