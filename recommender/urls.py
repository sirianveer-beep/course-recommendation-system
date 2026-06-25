from django.urls import path
from . import views

urlpatterns = [
    path('',                                  views.landing_page,         name='landing'),
    path('recommend/',                        views.recommend_view,       name='recommend'),
    path('courses/',                          views.all_courses,          name='all_courses'),
    path('course/<int:course_id>/',           views.course_detail,        name='course_detail'),
    path('enroll/<int:course_id>/',           views.enroll_course,        name='enroll_course'),
    path('contact/',                          views.contact_view,         name='contact'),
    path('progress/',                         views.my_progress,          name='my_progress'),
    path('progress/<int:course_id>/update/',  views.update_progress,      name='update_progress'),
    path('certificate/<int:course_id>/',      views.certificate,          name='certificate'),
    path('dashboard/',                        views.admin_dashboard,      name='dashboard'),
    path('analytics/',                        views.user_analytics,       name='user_analytics'),
    path('chatbot/',                          views.chatbot_view,         name='chatbot'),
    path('notifications/',                    views.notifications_view,   name='notifications'),
    path('blog/',                             views.blog_list,            name='blog_list'),
    path('blog/<int:post_id>/',               views.blog_detail,          name='blog_detail'),
    path('leaderboard/',                      views.leaderboard,          name='leaderboard'),
    path('quiz/<int:course_id>/',             views.take_quiz,            name='take_quiz'),
    path('profile/<str:username>/',           views.public_profile,       name='public_profile'),    path('search/suggestions/',               views.search_suggestions,   name='search_suggestions'),
    path('teacher/',                          views.teacher_dashboard,    name='teacher_dashboard'),
    path('course/<int:course_id>/lessons/',   views.course_lessons,       name='course_lessons'),
    path('ai-generator/',                     views.ai_course_generator,  name='ai_course_generator'),
    path('ai-generator/save/',                views.save_generated_course,name='save_generated_course'),
    path('wishlist/',                         views.wishlist,             name='wishlist'),
    path('bookmark/<int:course_id>/',         views.toggle_bookmark,      name='toggle_bookmark'),
    path('course/<int:course_id>/related/',   views.related_courses,      name='related_courses'),
    path('course/<int:course_id>/discussion/',views.course_discussion,    name='course_discussion'),
    path('newsletter/', views.newsletter_subscribe, name='newsletter'),
    path('admin-profile/', views.admin_profile, name='admin_profile'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('admin-profile/update/', views.update_admin_profile, name='update_admin_profile'),   
    path('teachers/',  views.all_teachers, name='all_teachers'),
]



