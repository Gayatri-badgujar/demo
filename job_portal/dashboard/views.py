from django.shortcuts import render
from companies.models import Job, Company
from django.contrib.auth.models import User


def home(request):
    stats = {
        'total_jobs': f"{Job.objects.count():,}+",
        'companies': f"{Company.objects.count():,}+",
        'users': f"{User.objects.count():,}+",
    }
    return render(request, 'dashboard/home.html', {'stats': stats})
