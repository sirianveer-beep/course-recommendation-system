from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Course(models.Model):
    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    title        = models.CharField(max_length=200)
    description  = models.TextField()
    category     = models.ForeignKey(Category, on_delete=models.CASCADE)
    level        = models.CharField(max_length=20, choices=LEVEL_CHOICES)
    tags         = models.CharField(max_length=300, blank=True,
                                    help_text="Comma-separated keywords")
    rating       = models.FloatField(default=0.0)
    created_at   = models.DateTimeField(auto_now_add=True)
    created_by   = models.ForeignKey('auth.User', on_delete=models.SET_NULL,
                                     null=True, blank=True,
                                     related_name='created_courses')
    intro_video  = models.URLField(blank=True,
                                   help_text="YouTube URL for course intro")
    duration_hrs = models.FloatField(default=0,
                                     help_text="Total duration in hours")
    is_featured = models.BooleanField(default=False)
    is_trending = models.BooleanField(default=False)
    thumbnail   = models.URLField(blank=True,
                               help_text="Cover image URL")

    def __str__(self):
        return self.title


class Lesson(models.Model):
    course      = models.ForeignKey(Course, on_delete=models.CASCADE,
                                    related_name='lessons')
    title       = models.CharField(max_length=200)
    video_url   = models.URLField(blank=True,
                                  help_text="YouTube URL")
    description = models.TextField(blank=True)
    order       = models.IntegerField(default=0)
    duration    = models.IntegerField(default=0,
                                      help_text="Duration in minutes")

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} - {self.title}"

    def get_embed_url(self):
        url = self.video_url
        if 'youtube.com/watch?v=' in url:
            vid_id = url.split('v=')[1].split('&')[0]
            return f'https://www.youtube.com/embed/{vid_id}'
        if 'youtu.be/' in url:
            vid_id = url.split('youtu.be/')[1]
            return f'https://www.youtube.com/embed/{vid_id}'
        return url


class BlogPost(models.Model):
    title      = models.CharField(max_length=200)
    content    = models.TextField()
    author     = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published  = models.BooleanField(default=True)
    image_url  = models.URLField(blank=True,
                                 help_text="Optional cover image URL")

    def __str__(self):
        return self.title


class Quiz(models.Model):
    course     = models.OneToOneField(Course, on_delete=models.CASCADE)
    title      = models.CharField(max_length=200)
    pass_score = models.IntegerField(default=70)

    def __str__(self):
        return f"Quiz: {self.course.title}"


class Question(models.Model):
    quiz     = models.ForeignKey(Quiz, on_delete=models.CASCADE,
                                 related_name='questions')
    text     = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct  = models.CharField(max_length=1, choices=[
        ('a', 'A'), ('b', 'B'), ('c', 'C'), ('d', 'D')
    ])

    def __str__(self):
        return self.text[:50]


class QuizResult(models.Model):
    user     = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    quiz     = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    score    = models.IntegerField()
    passed   = models.BooleanField()
    taken_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title}: {self.score}%"
    
class CourseComment(models.Model):
    course     = models.ForeignKey(Course, on_delete=models.CASCADE,
                                   related_name='comments')
    user       = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    content    = models.TextField()
    parent     = models.ForeignKey('self', on_delete=models.CASCADE,
                                   null=True, blank=True,
                                   related_name='replies')
    created_at = models.DateTimeField(auto_now_add=True)
    likes      = models.IntegerField(default=0)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} on {self.course.title}"


class Enrollment(models.Model):
    user        = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    course      = models.ForeignKey(Course, on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    progress    = models.FloatField(default=0.0)

    class Meta:
        unique_together = ['user', 'course']

    def __str__(self):
        return f"{self.user.username} - {self.course.title}"