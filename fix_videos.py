from courses.models import Lesson
updated = 0
for lesson in Lesson.objects.all():
    if 'watch?v=' in lesson.video_url:
        vid = lesson.video_url.split('watch?v=')[-1]
        lesson.video_url = 'https://www.youtube.com/embed/' + vid
        lesson.save()
        updated += 1
print(updated)