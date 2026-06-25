with open('templates/recommender/teacher_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("Has onclick:", 'onclick' in content)
print("Has modal:", 'Modal' in content or 'modal' in content)
print("Stats section:", content[content.find('STATS'):content.find('STATS')+200] if 'STATS' in content else 'NOT FOUND')
