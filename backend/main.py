from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import json
import re
import hashlib
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, 'users.json')

class SignupRequest(BaseModel):
    username: str
    email: str
    password: str

class SigninRequest(BaseModel):
    email: str
    password: str

class ProfileResponse(BaseModel):
    username: str

class AnalyzeRequest(BaseModel):
    resume: str

class CompanyMatch(BaseModel):
    company: str
    score: int

class AnalyzeResponse(BaseModel):
    candidate: str
    skills: List[str]
    top_matches: List[CompanyMatch]
    strengths: List[str]
    improvements: List[str]
    recommendation: str

app = FastAPI(
    title='Nextern AI Backend',
    description='Resume analysis API for Nextern AI frontend integration.',
    version='1.0.0'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

COMMON_SKILLS = [
    'Python', 'JavaScript', 'TypeScript', 'React.js', 'Node.js', 'FastAPI',
    'Django', 'Flask', 'SQL', 'PostgreSQL', 'MongoDB', 'AWS', 'Docker',
    'Kubernetes', 'Machine Learning', 'Data Analysis', 'HTML', 'CSS',
    'Git', 'REST', 'GraphQL', 'TensorFlow', 'PyTorch'
]

TOP_COMPANIES = [
    {'company': 'Razorpay', 'score': 88},
    {'company': 'Google', 'score': 84},
    {'company': 'Amazon', 'score': 81},
    {'company': 'Microsoft', 'score': 79},
    {'company': 'Tesla', 'score': 76},
]

STRENGTHS = [
    'Full Stack Development',
    'AI Product Building',
    'Project Delivery',
    'Collaboration & Communication',
    'Cloud Deployment',
]

IMPROVEMENTS = [
    'System Design',
    'Advanced DSA',
    'Interview Preparation',
    'Technical Writing',
    'Architectural Planning',
]

NAME_PATTERNS = [
    r'^Name\s*[:\-]\s*(.+)$',
    r'^Candidate\s*[:\-]\s*(.+)$',
    r'^(.+)\n',
]


def load_users():
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w', encoding='utf-8') as stream:
            json.dump({}, stream, indent=2)
    with open(USERS_FILE, 'r', encoding='utf-8') as stream:
        return json.load(stream)


def save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as stream:
        json.dump(users, stream, indent=2)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def generate_token() -> str:
    return secrets.token_urlsafe(32)


def get_current_user(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith('Bearer '):
        raise HTTPException(status_code=401, detail='Authentication required.')
    token = authorization.split(' ', 1)[1]
    users = load_users()
    for user in users.values():
        if user.get('token') == token:
            return user
    raise HTTPException(status_code=401, detail='Invalid or expired token.')


def extract_candidate_name(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for pattern in NAME_PATTERNS:
        for line in lines[:5]:
            match = re.match(pattern, line, re.IGNORECASE)
            if match:
                return match.group(1).strip()
    if lines:
        first = lines[0]
        if len(first.split()) <= 4:
            return first
    return 'Candidate'


def extract_skills(text: str) -> List[str]:
    found = []
    lowercase = text.lower()
    for skill in COMMON_SKILLS:
        if skill.lower() in lowercase:
            found.append(skill)
    return found[:8] if found else ['Python', 'React.js', 'Node.js']


def choose_company_matches(text: str) -> List[dict]:
    if 'payment' in text.lower() or 'fintech' in text.lower():
        return TOP_COMPANIES[:3]
    if 'machine learning' in text.lower() or 'ai' in text.lower():
        return [TOP_COMPANIES[1], TOP_COMPANIES[2], TOP_COMPANIES[3]]
    return TOP_COMPANIES[:3]


def choose_strengths(text: str) -> List[str]:
    strengths = []
    if 'full stack' in text.lower() or 'frontend' in text.lower() or 'backend' in text.lower():
        strengths.append('Full Stack Development')
    if 'ai' in text.lower() or 'machine learning' in text.lower():
        strengths.append('AI Product Building')
    if 'team' in text.lower() or 'collabor' in text.lower():
        strengths.append('Project Delivery')
    if not strengths:
        strengths = STRENGTHS[:2]
    return strengths[:3]


def choose_improvements(text: str) -> List[str]:
    improvements = []
    if 'system design' not in text.lower():
        improvements.append('System Design')
    if 'data structures' not in text.lower() and 'algorithms' not in text.lower():
        improvements.append('Advanced DSA')
    if 'cloud' not in text.lower():
        improvements.append('Cloud Deployment')
    if not improvements:
        improvements = IMPROVEMENTS[:2]
    return improvements[:2]


def choose_recommendation(text: str) -> str:
    if 'intern' in text.lower() or 'internship' in text.lower():
        return 'Apply for Software Engineering Internship roles'
    if 'machine learning' in text.lower() or 'ai' in text.lower():
        return 'Apply for AI / ML Engineering roles'
    return 'Apply for Software Engineering Roles'


@app.post('/signup')
def signup(request: SignupRequest):
    users = load_users()
    email = request.email.lower()
    if email in users:
        raise HTTPException(status_code=400, detail='Email already registered.')
    token = generate_token()
    users[email] = {
        'username': request.username.strip(),
        'password': hash_password(request.password),
        'token': token,
    }
    save_users(users)
    return { 'token': token, 'username': users[email]['username'] }


@app.post('/signin')
def signin(request: SigninRequest):
    users = load_users()
    email = request.email.lower()
    if email not in users:
        raise HTTPException(status_code=401, detail='Invalid email or password.')
    user = users[email]
    if user['password'] != hash_password(request.password):
        raise HTTPException(status_code=401, detail='Invalid email or password.')
    token = generate_token()
    user['token'] = token
    users[email] = user
    save_users(users)
    return { 'token': token, 'username': user['username'] }


@app.get('/profile', response_model=ProfileResponse)
def profile(current_user: dict = Depends(get_current_user)):
    return { 'username': current_user['username'] }


@app.post('/analyze', response_model=AnalyzeResponse)
def analyze_resume(request: AnalyzeRequest, current_user: dict = Depends(get_current_user)):
    resume_text = request.resume.strip()
    if not resume_text:
        raise HTTPException(status_code=400, detail='Resume text is required.')

    analysis = {
        'candidate': extract_candidate_name(resume_text),
        'skills': extract_skills(resume_text),
        'top_matches': choose_company_matches(resume_text),
        'strengths': choose_strengths(resume_text),
        'improvements': choose_improvements(resume_text),
        'recommendation': choose_recommendation(resume_text),
    }
    return analysis
