from django.shortcuts import render, get_object_or_404
from .models import Company, Job

def company_list(request):
    companies = Company.objects.prefetch_related('jobs').all().order_by('name')
    context = {
        'companies': companies,
        'total_companies': companies.count(),
        'total_jobs': Job.objects.count(),
    }
    return render(request, 'companies/company_list.html', context)

def company_detail(request, pk):
    company = get_object_or_404(Company, pk=pk)
    jobs = company.jobs.all()
    context = {
        'company': company,
        'jobs': jobs,
    }
    return render(request, 'companies/company_detail.html', context)

def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)
    related_jobs = Job.objects.filter(company=job.company).exclude(pk=pk)[:3]
    
    match_score = None
    if request.user.is_authenticated:
        from accounts.models import Profile
        from .utils import calculate_match_score
        try:
            profile = request.user.profile
            match_score = calculate_match_score(profile, job)
        except Profile.DoesNotExist:
            pass

    context = {
        'job': job,
        'related_jobs': related_jobs,
        'match_score': match_score,
    }
    return render(request, 'companies/job_detail.html', context)
