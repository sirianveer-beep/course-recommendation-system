with open('templates/recommender/teacher_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

old = '<div class="col-md-4">\n        <div class="card border-0 shadow-sm rounded-4 p-4 text-center">\n          <div class="mb-2" style="font-size:2.5rem;">\U0001f4da</div>\n          <h3 class="fw-bold text-warning">{{ courses.count }}</h3>\n          <p class="text-muted mb-0">Total Courses</p>\n        </div>\n      </div>\n      <div class="col-md-4">\n        <div class="card border-0 shadow-sm rounded-4 p-4 text-center">\n          <div class="mb-2" style="font-size:2.5rem;">\U0001f468\u200d\U0001f393</div>\n          <h3 class="fw-bold text-primary">{{ total_students }}</h3>\n          <p class="text-muted mb-0">Total Students</p>\n        </div>\n      </div>\n      <div class="col-md-4">\n        <div class="card border-0 shadow-sm rounded-4 p-4 text-center">\n          <div class="mb-2" style="font-size:2.5rem;">\U0001f4ca</div>\n          <h3 class="fw-bold text-success">{{ total_enrollments }}</h3>\n          <p class="text-muted mb-0">Total Enrollments</p>\n        </div>\n      </div>'

new = '''<div class="col-md-4" onclick="showPanel('courses')" style="cursor:pointer;">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center" style="transition:0.2s;border:2px solid transparent;" onmouseover="this.style.borderColor='#f59e0b'" onmouseout="this.style.borderColor='transparent'">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F4DA;</div>
          <h3 class="fw-bold text-warning">{{ courses.count }}</h3>
          <p class="text-muted mb-0">Total Courses</p>
          <small class="text-warning fw-bold">Click to view</small>
        </div>
      </div>
      <div class="col-md-4" onclick="showPanel('students')" style="cursor:pointer;">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center" style="transition:0.2s;border:2px solid transparent;" onmouseover="this.style.borderColor='#3b82f6'" onmouseout="this.style.borderColor='transparent'">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F468;&#x200D;&#x1F393;</div>
          <h3 class="fw-bold text-primary">{{ total_students }}</h3>
          <p class="text-muted mb-0">Total Students</p>
          <small class="text-primary fw-bold">Click to view</small>
        </div>
      </div>
      <div class="col-md-4" onclick="showPanel('enrollments')" style="cursor:pointer;">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center" style="transition:0.2s;border:2px solid transparent;" onmouseover="this.style.borderColor='#10b981'" onmouseout="this.style.borderColor='transparent'">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F4CA;</div>
          <h3 class="fw-bold text-success">{{ total_enrollments }}</h3>
          <p class="text-muted mb-0">Total Enrollments</p>
          <small class="text-success fw-bold">Click to view</small>
        </div>
      </div>

      <!-- OVERLAY PANEL -->
      <div id="overlayPanel" style="display:none;position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,0.5);z-index:9999;justify-content:center;align-items:center;">
        <div style="background:white;border-radius:16px;width:90%;max-width:850px;max-height:80vh;overflow-y:auto;padding:28px;position:relative;">
          <button onclick="closePanel()" style="position:absolute;top:12px;right:16px;font-size:1.5rem;background:none;border:none;cursor:pointer;">&times;</button>

          <!-- COURSES -->
          <div id="panel-courses" style="display:none;">
            <h4 class="fw-bold mb-3">&#x1F4DA; All Courses ({{ all_courses.count }})</h4>
            <table class="table table-hover">
              <thead class="table-warning"><tr><th>#</th><th>Title</th><th>Category</th><th>Level</th><th>Rating</th><th></th></tr></thead>
              <tbody>
                {% for c in all_courses %}
                <tr>
                  <td>{{ forloop.counter }}</td>
                  <td><strong>{{ c.title }}</strong></td>
                  <td><span class="badge bg-info">{{ c.category }}</span></td>
                  <td><span class="badge bg-secondary">{{ c.level }}</span></td>
                  <td>&#x2B50; {{ c.rating }}</td>
                  <td><a href="{% url 'course_detail' c.id %}" class="btn btn-sm btn-outline-warning">View</a></td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>

          <!-- STUDENTS -->
          <div id="panel-students" style="display:none;">
            <h4 class="fw-bold mb-3">&#x1F468;&#x200D;&#x1F393; All Students ({{ total_students }})</h4>
            <table class="table table-hover">
              <thead class="table-primary"><tr><th>#</th><th>Username</th><th>Email</th><th>Course</th><th>Enrolled On</th></tr></thead>
              <tbody>
                {% for e in enrollments %}
                <tr>
                  <td>{{ forloop.counter }}</td>
                  <td><strong>{{ e.user.username }}</strong></td>
                  <td>{{ e.user.email }}</td>
                  <td>{{ e.course.title }}</td>
                  <td>{{ e.enrolled_at|date:"d M Y" }}</td>
                </tr>
                {% endfor %}
              </tbody>
            </table>
          </div>

          <!-- ENROLLMENTS -->
          <div id="panel-enrollments" style="display:none;">
            <h4 class="fw-bold mb-3">&#x1F4CA; All Enrollments ({{ total_enrollments }})</h4>
            <table class="table table-hover">
              <thead class="table-success"><tr><th>#</th><th>Student</th><th>Course</th><th>Date</th><th>Status</th></tr></thead>
              <tbody>
                {% for e in enrollments %}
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

        </div>
      </div>

      <script>
      function showPanel(type) {
        document.getElementById("panel-courses").style.display = "none";
        document.getElementById("panel-students").style.display = "none";
        document.getElementById("panel-enrollments").style.display = "none";
        document.getElementById("panel-" + type).style.display = "block";
        document.getElementById("overlayPanel").style.display = "flex";
      }
      function closePanel() {
        document.getElementById("overlayPanel").style.display = "none";
      }
      document.addEventListener("keydown", function(e){ if(e.key==="Escape") closePanel(); });
      </script>'''

print("Found:", old in content)
if old in content:
    content = content.replace(old, new, 1)
    with open('templates/recommender/teacher_dashboard.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Done!")
else:
    print("FAILED")
