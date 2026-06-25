with open('templates/recommender/dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

old = '''<!-- Stats Cards -->
<div class="row mb-4">
  <div class="col-md-2 col-6 mb-3">
    <div class="card text-white bg-primary shadow text-center p-3">
      <h3>{{ total_users }}</h3><p class="mb-0 small">Users</p>
    </div>
  </div>
  <div class="col-md-2 col-6 mb-3">
    <div class="card text-white bg-success shadow text-center p-3">
      <h3>{{ total_courses }}</h3><p class="mb-0 small">Courses</p>
    </div>
  </div>
  <div class="col-md-2 col-6 mb-3">
    <div class="card text-white bg-warning shadow text-center p-3">
      <h3>{{ total_enrollments }}</h3><p class="mb-0 small">Enrollments</p>
    </div>
  </div>
  <div class="col-md-2 col-6 mb-3">
    <div class="card text-white bg-danger shadow text-center p-3">
      <h3>{{ total_reviews }}</h3><p class="mb-0 small">Reviews</p>
    </div>
  </div>
  <div class="col-md-2 col-6 mb-3">
    <div class="card text-white bg-info shadow text-center p-3">
      <h3>{{ total_posts }}</h3><p class="mb-0 small">Blog Posts</p>
    </div>
  </div>
</div>'''

new = '''<!-- Stats Cards -->
<div class="row mb-4">
  <div class="col-md-2 col-6 mb-3" onclick="showAdminPanel('users')" style="cursor:pointer;">
    <div class="card text-white bg-primary shadow text-center p-3" onmouseover="this.style.opacity=0.85" onmouseout="this.style.opacity=1">
      <h3>{{ total_users }}</h3><p class="mb-0 small">Users</p><small>Click to view</small>
    </div>
  </div>
  <div class="col-md-2 col-6 mb-3" onclick="showAdminPanel('courses')" style="cursor:pointer;">
    <div class="card text-white bg-success shadow text-center p-3" onmouseover="this.style.opacity=0.85" onmouseout="this.style.opacity=1">
      <h3>{{ total_courses }}</h3><p class="mb-0 small">Courses</p><small>Click to view</small>
    </div>
  </div>
  <div class="col-md-2 col-6 mb-3" onclick="showAdminPanel('enrollments')" style="cursor:pointer;">
    <div class="card text-white bg-warning shadow text-center p-3" onmouseover="this.style.opacity=0.85" onmouseout="this.style.opacity=1">
      <h3>{{ total_enrollments }}</h3><p class="mb-0 small">Enrollments</p><small>Click to view</small>
    </div>
  </div>
  <div class="col-md-2 col-6 mb-3" onclick="showAdminPanel('reviews')" style="cursor:pointer;">
    <div class="card text-white bg-danger shadow text-center p-3" onmouseover="this.style.opacity=0.85" onmouseout="this.style.opacity=1">
      <h3>{{ total_reviews }}</h3><p class="mb-0 small">Reviews</p><small>Click to view</small>
    </div>
  </div>
  <div class="col-md-2 col-6 mb-3">
    <div class="card text-white bg-info shadow text-center p-3">
      <h3>{{ total_posts }}</h3><p class="mb-0 small">Blog Posts</p>
    </div>
  </div>
</div>

<!-- ADMIN OVERLAY PANEL -->
<div id="adminPanel" style="display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.55);z-index:9999;justify-content:center;align-items:center;">
  <div style="background:white;border-radius:16px;width:92%;max-width:900px;max-height:82vh;overflow-y:auto;padding:28px;position:relative;">
    <button onclick="closeAdminPanel()" style="position:absolute;top:12px;right:16px;font-size:1.5rem;background:none;border:none;cursor:pointer;">&times;</button>

    <div id="admin-panel-users" style="display:none;">
      <h4 class="fw-bold mb-3">👥 All Users ({{ total_users }})</h4>
      <table class="table table-hover table-sm">
        <thead class="table-primary"><tr><th>#</th><th>Username</th><th>Email</th><th>Joined</th><th>Role</th></tr></thead>
        <tbody>
          {% for u in all_users %}
          <tr>
            <td>{{ forloop.counter }}</td>
            <td><strong>{{ u.username }}</strong></td>
            <td>{{ u.email }}</td>
            <td>{{ u.date_joined|date:"d M Y" }}</td>
            <td>{% if u.is_staff %}<span class="badge bg-danger">Admin</span>{% elif u.userprofile.is_teacher %}<span class="badge bg-success">Teacher</span>{% else %}<span class="badge bg-primary">Student</span>{% endif %}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>

    <div id="admin-panel-courses" style="display:none;">
      <h4 class="fw-bold mb-3">📚 All Courses ({{ total_courses }})</h4>
      <table class="table table-hover table-sm">
        <thead class="table-success"><tr><th>#</th><th>Title</th><th>Category</th><th>Level</th><th>Rating</th><th>Teacher</th></tr></thead>
        <tbody>
          {% for c in all_courses_list %}
          <tr>
            <td>{{ forloop.counter }}</td>
            <td><strong>{{ c.title }}</strong></td>
            <td><span class="badge bg-info">{{ c.category }}</span></td>
            <td><span class="badge bg-secondary">{{ c.level }}</span></td>
            <td>⭐ {{ c.rating }}</td>
            <td>{{ c.created_by.username|default:"—" }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>

    <div id="admin-panel-enrollments" style="display:none;">
      <h4 class="fw-bold mb-3">📊 All Enrollments ({{ total_enrollments }})</h4>
      <table class="table table-hover table-sm">
        <thead class="table-warning"><tr><th>#</th><th>Student</th><th>Course</th><th>Date</th><th>Status</th></tr></thead>
        <tbody>
          {% for e in all_enrollments_list %}
          <tr>
            <td>{{ forloop.counter }}</td>
            <td>{{ e.user.username }}</td>
            <td>{{ e.course.title }}</td>
            <td>{{ e.enrolled_at|date:"d M Y" }}</td>
            <td><span class="badge bg-success">Enrolled</span></td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>

    <div id="admin-panel-reviews" style="display:none;">
      <h4 class="fw-bold mb-3">💬 All Reviews ({{ total_reviews }})</h4>
      <table class="table table-hover table-sm">
        <thead class="table-danger"><tr><th>#</th><th>Student</th><th>Course</th><th>Rating</th><th>Review</th></tr></thead>
        <tbody>
          {% for r in all_reviews_list %}
          <tr>
            <td>{{ forloop.counter }}</td>
            <td>{{ r.user.username }}</td>
            <td>{{ r.course.title }}</td>
            <td>⭐ {{ r.rating }}</td>
            <td>{{ r.review|truncatechars:60 }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>

  </div>
</div>

<script>
function showAdminPanel(type) {
  ["users","courses","enrollments","reviews"].forEach(function(t){
    document.getElementById("admin-panel-"+t).style.display = "none";
  });
  document.getElementById("admin-panel-"+type).style.display = "block";
  document.getElementById("adminPanel").style.display = "flex";
}
function closeAdminPanel() {
  document.getElementById("adminPanel").style.display = "none";
}
document.addEventListener("keydown", function(e){ if(e.key==="Escape") closeAdminPanel(); });
window.onclick = function(e){ if(e.target===document.getElementById("adminPanel")) closeAdminPanel(); }
</script>'''

print("Found:", old in content)
if old in content:
    content = content.replace(old, new, 1)
    with open('templates/recommender/dashboard.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Template Done!")
else:
    print("NOT FOUND")
