import re

def calculate_match_score(user_profile, job):
    score = 0
    
    # 1. Skill Matching (Weight: 40)
    user_skills = set(s.strip().lower() for s in user_profile.skills.split(',') if s.strip())
    job_skills = set(s.strip().lower() for s in job.required_skills.split(',') if s.strip())
    
    if job_skills:
        skill_intersection = user_skills.intersection(job_skills)
        skill_score = (len(skill_intersection) / len(job_skills)) * 40
        score += skill_score
    else:
        score += 40 # No skills required? Rare but okay.

    # 2. Experience Matching (Weight: 25)
    if job.required_experience > 0:
        if user_profile.experience_years >= job.required_experience:
            score += 25
        elif user_profile.experience_years > 0:
            score += (user_profile.experience_years / job.required_experience) * 25
    else:
        score += 25

    # 3. Location Matching (Weight: 15)
    if user_profile.preferred_location and job.location:
        u_loc = user_profile.preferred_location.lower()
        j_loc = job.location.lower()
        if u_loc == j_loc or 'remote' in j_loc:
            score += 15
        elif u_loc in j_loc or j_loc in u_loc:
            score += 10
    elif not user_profile.preferred_location:
        score += 7 # Neutral score if no preference
    else:
        score += 0

    # 4. Salary Matching (Weight: 20)
    if user_profile.expected_salary and job.salary_range:
        # Extract numbers from range string like "$100k - $150k" or "100,000"
        salary_numbers = re.findall(r'(\d+)', job.salary_range.replace(',', ''))
        if salary_numbers:
            try:
                # Convert to absolute values (handle 'k' implicitly if numbers are small)
                vals = []
                for n in salary_numbers:
                    v = int(n)
                    if v < 1000: v *= 1000 # Assume 'k' if small
                    vals.append(v)
                
                max_job_salary = max(vals)
                if user_profile.expected_salary <= max_job_salary:
                    score += 20
                else:
                    # Give partial points if the gap is within 30%
                    ratio = float(max_job_salary) / float(user_profile.expected_salary)
                    if ratio > 0.7:
                        score += ratio * 20
            except:
                score += 10
        else:
            score += 10
    else:
        score += 15 # Be generous if data is missing to not penalize too much
        
    return min(round(score, 2), 100.0)
