import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'course_recommender.settings')
django.setup()

from courses.models import Category, Course

categories = {
    'Programming': ['Python for Beginners', 'Advanced Django', 'JavaScript Essentials'],
    'Data Science': ['Machine Learning A-Z', 'Deep Learning with TensorFlow', 'Data Analysis with Pandas'],
    'Web Dev':      ['HTML & CSS Bootcamp', 'React JS Complete Guide', 'Node.js & Express'],
    'AI':           ['NLP with Python', 'Computer Vision Basics', 'Reinforcement Learning'],
}

for cat_name, course_list in categories.items():
    cat, _ = Category.objects.get_or_create(name=cat_name)
    for title in course_list:
        Course.objects.get_or_create(
            title=title,
            defaults={
                'description': f'A comprehensive course on {title}.',
                'category': cat,
                'level': 'beginner',
                'tags': f'{cat_name.lower()}, {title.lower().replace(" ", ", ")}',
                'rating': 4.5,
            }
        )
print("✅ Sample data seeded!")