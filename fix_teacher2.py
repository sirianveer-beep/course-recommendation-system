with open('recommender/views.py', 'r', encoding='utf-8') as f:
    content = f.read()
content = content.replace(
    'teacher_courses = Course.objects.filter(created_by=request.user)',
    'teacher_courses = Course.objects.all()',
    1
)
with open('recommender/views.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done')
