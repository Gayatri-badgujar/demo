from django.contrib import admin
from django.utils.html import format_html
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'phone', 'experience_years', 
                    'preferred_location', 'completion_badge', 'resume_link')
    list_filter = ('experience_years', 'preferred_location')
    search_fields = ('user__username', 'user__email', 'full_name', 'skills')
    readonly_fields = ('completion_badge', 'resume_link')
    ordering = ('-user__date_joined',)
    
    fieldsets = (
        ('User Info', {
            'fields': ('user', 'full_name', 'phone')
        }),
        ('Professional Details', {
            'fields': ('education', 'skills', 'experience_years', 'preferred_location', 'expected_salary')
        }),
        ('Resume', {
            'fields': ('resume', 'resume_link')
        }),
    )

    def completion_badge(self, obj):
        pct = obj.completion_percentage
        if pct >= 80:
            color = '#10b981'
        elif pct >= 50:
            color = '#f59e0b'
        else:
            color = '#ef4444'
        return format_html(
            '<span style="background:{};color:#fff;padding:3px 10px;border-radius:50px;font-size:12px;font-weight:600;">{}</span>',
            color, f'{pct}%'
        )
    completion_badge.short_description = 'Profile %'

    def resume_link(self, obj):
        if obj.resume:
            return format_html(
                '<a href="{}" target="_blank" style="color:#4f46e5;font-weight:600;">'
                '<span>📄 Download Resume</span></a>',
                obj.resume.url
            )
        return format_html('<span style="color:#94a3b8;">No resume uploaded</span>')
    resume_link.short_description = 'Resume'
