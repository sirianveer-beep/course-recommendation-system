with open('recommender/views.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the teacher_dashboard render call and print it
idx = content.find("'recommender/teacher_dashboard.html'")
print(repr(content[idx-200:idx+300]))
