with open('templates/recommender/teacher_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the 3 stat cards with clickable buttons
old = '''      <div class="col-md-4">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center" style="cursor:pointer;" onclick="document.getElementById(\'coursesModal\').style.display=\'flex\'">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F4DA;</div>
          <h3 class="fw-bold text-warning">{{ courses.count }}</h3>
          <p class="text-muted mb-0">Total Courses</p>
          <small class="text-warning fw-bold">Click to view all</small>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center" style="cursor:pointer;" onclick="document.getElementById(\'studentsModal\').style.display=\'flex\'">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F468;&#x200D;&#x1F393;</div>
          <h3 class="fw-bold text-primary">{{ total_students }}</h3>
          <p class="text-muted mb-0">Total Students</p>
          <small class="text-primary fw-bold">Click to view all</small>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card border-0 shadow-sm rounded-4 p-4 text-center" style="cursor:pointer;" onclick="document.getElementById(\'enrollmentsModal\').style.display=\'flex\'">
          <div class="mb-2" style="font-size:2.5rem;">&#x1F4CA;</div>
          <h3 class="fw-bold text-success">{{ total_enrollments }}</h3>
          <p class="text-muted mb-0">Total Enrollments</p>
          <small class="text-success fw-bold">Click to view all</small>
        </div>
      </div>'''

print('old found:', old in content)
