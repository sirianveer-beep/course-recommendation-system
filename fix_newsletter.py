with open('templates/base.html', 'r', encoding='utf-8') as f:
    content = f.read()
import re
content = re.sub(r'<li><a [^>]*newsletter[^<]*</a></li>', '', content)
content = re.sub(r'<a [^>]*href="{% url .newsletter. %}"[^>]*>.*?</a>', '', content)
with open('templates/base.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done')
