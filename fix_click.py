with open('templates/recommender/teacher_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace(
    'data-bs-toggle="modal" data-bs-target="#coursesModal"',
    'onclick="document.getElementById(\'coursesModal\').style.display=\'flex\'"'
)
content = content.replace(
    'data-bs-toggle="modal" data-bs-target="#studentsModal"',
    'onclick="document.getElementById(\'studentsModal\').style.display=\'flex\'"'
)
content = content.replace(
    'data-bs-toggle="modal" data-bs-target="#enrollmentsModal"',
    'onclick="document.getElementById(\'enrollmentsModal\').style.display=\'flex\'"'
)

# Add custom modal CSS/JS before closing block
close_tag = '{% endblock %}'
custom = """
<style>
.custom-modal-overlay {
  display: none;
  position: fixed;
  top: 0; left: 0;
  width: 100%; height: 100%;
  background: rgba(0,0,0,0.5);
  z-index: 9999;
  align-items: center;
  justify-content: center;
}
.custom-modal-box {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 800px;
  max-height: 80vh;
  overflow-y: auto;
  padding: 24px;
  position: relative;
}
.custom-modal-close {
  position: absolute;
  top: 12px; right: 16px;
  font-size: 1.5rem;
  cursor: pointer;
  background: none;
  border: none;
}
</style>
<script>
function closeModal(id) {
  document.getElementById(id).style.display = 'none';
}
window.onclick = function(e) {
  ['coursesModal','studentsModal','enrollmentsModal'].forEach(function(id) {
    var m = document.getElementById(id);
    if (e.target === m) m.style.display = 'none';
  });
}
</script>
{% endblock %}"""

content = content.replace(
    '{% endblock %}',
    custom,
    1
)

# Fix modal divs to use custom overlay class
content = content.replace(
    '<div class="modal fade" id="coursesModal" tabindex="-1">',
    '<div class="custom-modal-overlay" id="coursesModal">\n      <div class="custom-modal-box">\n        <button class="custom-modal-close" onclick="closeModal(\'coursesModal\')">&times;</button>'
)
content = content.replace(
    '<div class="modal fade" id="studentsModal" tabindex="-1">',
    '<div class="custom-modal-overlay" id="studentsModal">\n      <div class="custom-modal-box">\n        <button class="custom-modal-close" onclick="closeModal(\'studentsModal\')">&times;</button>'
)
content = content.replace(
    '<div class="modal fade" id="enrollmentsModal" tabindex="-1">',
    '<div class="custom-modal-overlay" id="enrollmentsModal">\n      <div class="custom-modal-box">\n        <button class="custom-modal-close" onclick="closeModal(\'enrollmentsModal\')">&times;</button>'
)

# Fix modal inner structure - remove bootstrap modal divs
import re
content = re.sub(r'<div class="modal-dialog modal-lg">\s*<div class="modal-content">', '', content)
content = re.sub(r'</div>\s*</div>\s*</div>\s*<!-- (STUDENTS|ENROLLMENTS|COURSES) MODAL -->', '      </div>\n    </div>\n\n    <!-- \\1 MODAL -->', content)
content = re.sub(r'<div class="modal-header">', '<div style="margin-bottom:16px;">', content)
content = re.sub(r'<div class="modal-body">', '<div>', content)
content = re.sub(r'<button type="button" class="btn-close" data-bs-dismiss="modal"></button>', '', content)

with open('templates/recommender/teacher_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done')
