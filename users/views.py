from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .models import UserProfile
from django import forms
import pyotp
import qrcode
import base64
from io import BytesIO


class StudentProfileForm(forms.ModelForm):
    email = forms.EmailField(required=False, widget=forms.EmailInput(
        attrs={'placeholder': 'your@email.com', 'class': 'form-control'}))

    class Meta:
        model  = UserProfile
        fields = ['interests', 'skill_level', 'bio', 'avatar', 'phone']
        widgets = {
            'interests': forms.TextInput(
                attrs={'placeholder': 'e.g. python, AI, web development'}),
            'avatar': forms.URLInput(
                attrs={'placeholder': 'https://example.com/photo.jpg'}),
            'phone': forms.TextInput(
                attrs={'placeholder': '+919876543210'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user_id:
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        profile = super().save(commit)
        email = self.cleaned_data.get('email')
        if email:
            profile.user.email = email
            profile.user.save()
        return profile


class TeacherProfileForm(forms.ModelForm):
    email = forms.EmailField(required=False, widget=forms.EmailInput(
        attrs={'placeholder': 'your@email.com', 'class': 'form-control'}))

    class Meta:
        model  = UserProfile
        fields = ['bio', 'avatar', 'phone', 'designation', 'department', 'experience', 'expertise']
        widgets = {
            'avatar': forms.URLInput(
                attrs={'placeholder': 'https://example.com/photo.jpg'}),
            'phone': forms.TextInput(
                attrs={'placeholder': '+919876543210'}),
            'bio': forms.Textarea(
                attrs={'placeholder': 'Tell students about your expertise...', 'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user_id:
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        profile = super().save(commit)
        email = self.cleaned_data.get('email')
        if email:
            profile.user.email = email
            profile.user.save()
        return profile


def add_bootstrap(form):
    for field in form.fields.values():
        field.widget.attrs['class'] = 'form-control'
    return form


def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = request.POST.get('role', 'student')
            UserProfile.objects.create(user=user, role=role)
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('edit_profile')
    else:
        form = UserCreationForm()
    form = add_bootstrap(form)
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('recommend')
    else:
        form = AuthenticationForm()
    form = add_bootstrap(form)
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def edit_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if profile.role == 'teacher':
        FormClass = TeacherProfileForm
        template  = 'users/teacher_profile.html'
    else:
        FormClass = StudentProfileForm
        template  = 'users/profile.html'

    if request.method == 'POST':
        form = FormClass(request.POST, instance=profile)
        if form.is_valid():
            profile = form.save()
            if profile.role == 'teacher':
                return redirect('teacher_dashboard')
            else:
                return redirect('recommend')
    else:
        form = FormClass(instance=profile)
    form = add_bootstrap(form)
    return render(request, template, {'form': form, 'profile': profile})


@login_required
def setup_2fa(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if not profile.otp_secret:
        profile.otp_secret = pyotp.random_base32()
        profile.save()

    error = None

    if request.method == 'POST':
        token = request.POST.get('token', '')
        totp = pyotp.TOTP(profile.otp_secret)
        if totp.verify(token):
            profile.is_2fa_enabled = True
            profile.save()
            return redirect('2fa_success')
        else:
            error = 'Invalid code. Please try again.'

    totp = pyotp.TOTP(profile.otp_secret)
    uri = totp.provisioning_uri(
        name=request.user.email or request.user.username,
        issuer_name='CourseAI'
    )
    img = qrcode.make(uri)
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    qr_b64 = base64.b64encode(buffer.getvalue()).decode()

    return render(request, 'users/setup_2fa.html', {
        'qr_b64': qr_b64,
        'error': error,
    })


@login_required
def verify_otp(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    error = None

    if request.method == 'POST':
        token = request.POST.get('token', '')
        if profile.otp_secret:
            totp = pyotp.TOTP(profile.otp_secret)
            if totp.verify(token):
                return redirect('recommend')
            else:
                error = 'Invalid code. Please try again.'
        else:
            error = 'No 2FA set up yet.'

    return render(request, 'users/verify_otp.html', {'error': error})


@login_required
def twofa_success(request):
    return render(request, 'users/2fa_success.html')
