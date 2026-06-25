with open('templates/recommender/teacher_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()
content = content.replace('{% for c in all_courses %}', '{% for c in all_courses %}').replace(
    'All Courses ({{ all_courses.count }})', 'All Courses ({{ all_courses.count }})')
content = content.replace('{% for e in enrollments %}', '{% for e in all_enrollments %}')
with open('templates/recommender/teacher_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Done!")
