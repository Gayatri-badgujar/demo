from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    education = models.TextField(blank=True)
    skills = models.TextField(help_text="Enter skills separated by commas", blank=True)
    experience_years = models.IntegerField(default=0)
    preferred_location = models.CharField(max_length=255, blank=True)
    expected_salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"

    @property
    def completion_percentage(self):
        fields = [self.full_name, self.phone, self.education, self.skills, self.preferred_location, self.resume]
        filled = sum(1 for field in fields if field)
        return int((filled / len(fields)) * 100) if fields else 0
