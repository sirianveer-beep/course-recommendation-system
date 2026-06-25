import re

# Fix views.py
with open('recommender/views.py', 'r', encoding='utf-8') as f:
    content = f.read()

old = """    return render(request, 'recommender/teacher_dashboard.html', {
        'courses':           teacher_courses,
        'total_students':    total_students,
        'total_enrollments': total_enrollments,
    })"""

new = """    enrollments = CourseEnrollment.objects.filter(
        course__in=teacher_courses).select_related('user', 'course').order_by('-enrolled_at')
    return render(request, 'recommender/teacher_dashboard.html', {
        'courses':           teacher_courses,
        'total_students':    total_students,
        'total_enrollments': total_enrollments,
        'enrollments':       enrollments,
    })"""

content = content.replace(old, new, 1)
with open('recommender/views.py', 'w', encoding='utf-8') as f:
    f.write(content)

# Fix teacher_dashboard.html - add clickable cards + modals
with open('templates/recommender/teacher_dashboard.html', 'r', encoding='utf-8') as f:
    html = f.read()

old_cards = '''    <!-- STATS CARDS -->
    <div class="row g-4 mb-4">
      <div class="col-md-4">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F4DA;</div>
          <h3 class="fw-bold text-warning">{{ courses.count }}</h3>
          <p class="text-muted mb-0">Total Courses</p>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F468;&#x200D;&#x1F393;</div>
          <h3 class="fw-bold text-primary">{{ total_students }}</h3>
          <p class="text-muted mb-0">Total Students</p>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F4CA;</div>
          <h3 class="fw-bold text-success">{{ total_enrollments }}</h3>
          <p class="text-muted mb-0">Total Enrollments</p>
        </div>
      </div>
    </div>'''

new_cards = '''    <!-- STATS CARDS -->
    <div class="row g-4 mb-4">
      <div class="col-md-4">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center" style="cursor:pointer;" data-bs-toggle="modal" data-bs-target="#coursesModal">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F4DA;</div>
          <h3 class="fw-bold text-warning">{{ courses.count }}</h3>
          <p class="text-muted mb-0">Total Courses</p>
          <small class="text-warning fw-bold">Click to view all</small>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center" style="cursor:pointer;" data-bs-toggle="modal" data-bs-target="#studentsModal">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F468;&#x200D;&#x1F393;</div>
          <h3 class="fw-bold text-primary">{{ total_students }}</h3>
          <p class="text-muted mb-0">Total Students</p>
          <small class="text-primary fw-bold">Click to view all</small>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center" style="cursor:pointer;" data-bs-toggle="modal" data-bs-target="#enrollmentsModal">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F4CA;</div>
          <h3 class="fw-bold text-success">{{ total_enrollments }}</h3>
          <p class="text-muted mb-0">Total Enrollments</p>
          <small class="text-success fw-bold">Click to view all</small>
        </div>
      </div>
    </div>

    <!-- COURSES MODAL -->
    <div class="modal fade" id="coursesModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">&#x1F4DA; All My Courses ({{ courses.count }})</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <table class="table table-hover">
              <thead class="table-light"><tr><th>#</th><th>Title</th><th>Category</th><th>Level</th><th>Rating</th><th>Action</th></tr></thead>
              <tbody>
                {% for course in courses %}
                <tr>
                  <td>{{ forloop.counter }}</td>
                  <td><strong>{{ course.title }}</strong></td>
                  <td><span class="badge bg-info">{{ course.category }}</span></td>
                  <td><span class="badge bg-secondary">{{ course.level }}</span></td>
                  <td>&#x2B50; {{ course.rating }}</td>
                  <td><a href="{% url 'course_detail' course.id %}" class="btn btn-sm btn-outline-warning">View</a></td>
                </tr>
                {% empty %}
                <tr><td colspan="6" class="text-center text-muted">No courses found.</td></tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- STUDENTS MODAL -->
    <div class="modal fade" id="studentsModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">&#x1F468;&#x200D;&#x1F393; All Students ({{ total_students }})</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <table class="table table-hover">
              <thead class="table-light"><tr><th>#</th><th>Student</th><th>Email</th><th>Course</th><th>Enrolled On</th></tr></thead>
              <tbody>
                {% for e in enrollments %}
                <tr>
                  <td>{{ forloop.counter }}</td>
                  <td><strong>{{ e.user.username }}</strong></td>
                  <td>{{ e.user.email }}</td>
                  <td>{{ e.course.title }}</td>
                  <td>{{ e.enrolled_at|date:"d M Y" }}</td>
                </tr>
                {% empty %}
                <tr><td colspan="5" class="text-center text-muted">No students yet.</td></tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- ENROLLMENTS MODAL -->
    <div class="modal fade" id="enrollmentsModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">&#x1F4CA; All Enrollments ({{ total_enrollments }})</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <table class="table table-hover">
              <thead class="table-light"><tr><th>#</th><th>Student</th><th>Course</th><th>Date</th><th>Status</th></tr></thead>
              <tbody>
                {% for e in enrollments %}
                <tr>
                  <td>{{ forloop.counter }}</td>
                  <td>{{ e.user.username }}</td>
                  <td>{{ e.course.title }}</td>
                  <td>{{ e.enrolled_at|date:"d M Y" }}</td>
                  <td><span class="badge bg-success">Enrolled</span></td>
                </tr>
                {% empty %}
                <tr><td colspan="5" class="text-center text-muted">No enrollments yet.</td></tr>
                {% endfor %}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>'''

html = html.replace(old_cards, new_cards, 1)
with open('templates/recommender/teacher_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('All done!')
