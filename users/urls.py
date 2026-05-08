from django.urls import path
from . import views

urlpatterns = [
    path('register/',   views.register_view, name='register'),
    path('login/',      views.login_view,    name='login'),
    path('logout/',     views.logout_view,   name='logout'),
    path('profile/',    views.edit_profile,  name='edit_profile'),
    path('setup-2fa/',  views.setup_2fa,     name='setup_2fa'),
    path('verify-otp/', views.verify_otp,    name='verify_otp'),
    path('2fa-success/',views.twofa_success, name='2fa_success'),
]