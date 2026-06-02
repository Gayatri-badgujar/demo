import pdfplumber
import spacy
import re

# Load NLP model
try:
    nlp = spacy.load("en_core_web_sm")
except:
    nlp = None

def extract_text_from_pdf(pdf_path):
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    except Exception as e:
        print(f"Error extracting PDF: {e}")
    return text

def parse_resume(pdf_path):
    text = extract_text_from_pdf(pdf_path)
    if not text:
        return {}

    data = {
        'skills': [],
        'education': '',
        'experience_years': 0
    }

    # Basic skill extraction (can be improved with a skill database)
    common_skills = [
        'Python', 'Django', 'Flask', 'FastAPI', 'PyTorch', 'TensorFlow', 'Pandas', 'NumPy',
        'React', 'JavaScript', 'TypeScript', 'Node.js', 'Vue.js', 'Angular', 'Next.js',
        'SQL', 'PostgreSQL', 'MySQL', 'MongoDB', 'Redis', 'Elasticsearch',
        'AWS', 'Docker', 'Kubernetes', 'GCP', 'Azure', 'Terraform', 'CI/CD',
        'Java', 'Spring Boot', 'C++', 'C#', '.NET', 'Go', 'Rust', 'PHP', 'Laravel',
        'Git', 'HTML', 'CSS', 'Sass', 'Tailwind', 'Bootstrap',
        'Project Management', 'Agile', 'Scrum', 'Data Analysis', 'Machine Learning', 'AI'
    ]
    for skill in common_skills:
        if re.search(rf'\b{re.escape(skill)}\b', text, re.IGNORECASE):
            data['skills'].append(skill)

    # Basic education extraction
    edu_keywords = ['Bachelor', 'Master', 'PhD', 'University', 'College', 'Institute', 'B.Tech', 'M.Tech', 'MBA']
    edu_lines = []
    for line in text.split('\n'):
        if any(keyword.lower() in line.lower() for keyword in edu_keywords):
            edu_lines.append(line.strip())
    data['education'] = "\n".join(edu_lines[:3])

    # Basic experience extraction (looking for digits followed by "year")
    exp_match = re.search(r'(\d+)\+?\s*years?\s*of\s*experience', text, re.IGNORECASE)
    if exp_match:
        data['experience_years'] = int(exp_match.group(1))

    return data
