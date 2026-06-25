with open('recommender/views.py', 'r', encoding='utf-8') as f:
    content = f.read()

old = "    return render(request, 'recommender/teacher_dashboard.html', {\n        'courses':            teacher_courses,\n        'total_students':     total_students,\n        'total_enrollments':  total_enrollments,"

new = "    all_courses = Course.objects.filter(created_by=request.user)\n    all_enrollments = CourseEnrollment.objects.filter(course__in=teacher_courses).select_related('user','course').order_by('-enrolled_at')\n    return render(request, 'recommender/teacher_dashboard.html', {\n        'courses':            teacher_courses,\n        'all_courses':        all_courses,\n        'all_enrollments':    all_enrollments,\n        'total_students':     total_students,\n        'total_enrollments':  total_enrollments,"

print("Found:", old in content)
if old in content:
    content = content.replace(old, new, 1)
    with open('recommender/views.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Done!")
