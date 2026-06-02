from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import ProfileForm
from .models import Profile
from .utils import parse_resume
from companies.models import Job
from companies.utils import calculate_match_score


@login_required
def profile_view(request):
    profile = get_object_or_404(Profile, user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile_instance = form.save(commit=False)

            # If a new resume is uploaded, parse it
            if 'resume' in request.FILES:
                profile_instance.save()  # Save first to get the file path
                parsed_data = parse_resume(profile_instance.resume.path)
                if parsed_data:
                    if not profile_instance.skills:
                        profile_instance.skills = ", ".join(parsed_data.get('skills', []))
                    if not profile_instance.education:
                        profile_instance.education = parsed_data.get('education', '')
                    if profile_instance.experience_years == 0:
                        profile_instance.experience_years = parsed_data.get('experience_years', 0)

            profile_instance.save()
            messages.success(request, "✅ Profile updated successfully! Your recommendations have been refreshed.")
            return redirect('accounts:dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'accounts/profile.html', {'form': form, 'profile': profile})


@login_required
def user_dashboard(request):
    profile = get_object_or_404(Profile, user=request.user)

    # Get all jobs and calculate AI match scores
    jobs = Job.objects.select_related('company').all()
    recommendations = []

    for job in jobs:
        score = calculate_match_score(profile, job)
        if score > 0:
            recommendations.append({
                'job': job,
                'score': round(score, 1)
            })

    # Sort by score descending, show top 8
    recommendations = sorted(recommendations, key=lambda x: x['score'], reverse=True)[:8]

    return render(request, 'accounts/user_dashboard.html', {
        'profile': profile,
        'recommendations': recommendations,
    })


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"🎉 Welcome to EliteHire, {user.username}! Complete your profile to get AI matches.")
            return redirect('accounts:profile')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    else:
        form = UserCreationForm()
    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"👋 Welcome back, {username}!")
                next_url = request.GET.get('next', 'accounts:dashboard')
                return redirect(next_url)
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out. See you soon! 👋")
    return redirect('dashboard:home')
