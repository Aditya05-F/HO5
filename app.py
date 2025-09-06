from flask import Flask, request, jsonify, render_template_string, redirect, url_for, flash
import json
import os
import re
from datetime import datetime
from werkzeug.utils import secure_filename
import mimetypes

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'  # Change this in production

# Configure upload settings
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx', 'doc'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Create upload directory if it doesn't exist
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Career paths with required skills
CAREER_PATHS = {
    "data_science": {
        "name": "Data Science",
        "description": "Analyze and interpret complex data to help organizations make informed decisions",
        "skills": ["python", "sql", "pandas", "numpy", "matplotlib", "scikit-learn", "tensorflow", "jupyter", "statistics", "machine_learning"],
        "keywords": ["data", "analytics", "statistics", "machine learning", "python", "r", "sql", "visualization", "pandas", "numpy"]
    },
    "full_stack_web": {
        "name": "Full Stack Web Development", 
        "description": "Build complete web applications from frontend to backend",
        "skills": ["html", "css", "javascript", "react", "node", "express", "mongodb", "sql", "git", "api_development"],
        "keywords": ["web development", "frontend", "backend", "javascript", "html", "css", "react", "angular", "vue", "node.js"]
    },
    "mobile_development": {
        "name": "Mobile App Development",
        "description": "Create mobile applications for iOS and Android platforms",
        "skills": ["java", "kotlin", "swift", "react_native", "flutter", "mobile_ui", "app_store", "api_integration"],
        "keywords": ["mobile", "android", "ios", "java", "kotlin", "swift", "react native", "flutter", "app development"]
    },
    "devops_engineer": {
        "name": "DevOps Engineer",
        "description": "Bridge development and operations to automate and streamline software deployment",
        "skills": ["linux", "docker", "kubernetes", "aws", "jenkins", "git", "python", "bash", "monitoring", "ci_cd"],
        "keywords": ["devops", "docker", "kubernetes", "aws", "jenkins", "ci/cd", "linux", "automation", "deployment"]
    },
    "ai_ml_engineer": {
        "name": "AI/ML Engineer",
        "description": "Design and implement artificial intelligence and machine learning solutions",
        "skills": ["python", "tensorflow", "pytorch", "scikit-learn", "deep_learning", "nlp", "computer_vision", "model_deployment", "cloud_ml"],
        "keywords": ["artificial intelligence", "machine learning", "deep learning", "tensorflow", "pytorch", "nlp", "computer vision", "ai"]
    },
    "cybersecurity": {
        "name": "Cybersecurity Specialist",
        "description": "Protect organizations from digital threats and security vulnerabilities",
        "skills": ["networking", "linux", "python", "penetration_testing", "incident_response", "cryptography", "security_tools", "compliance"],
        "keywords": ["cybersecurity", "security", "penetration testing", "incident response", "networking", "cryptography", "compliance"]
    },
    "game_development": {
        "name": "Game Development",
        "description": "Create engaging games for various platforms",
        "skills": ["unity", "c#", "blender", "game_design", "3d_modeling", "physics", "animation", "game_engines"],
        "keywords": ["game development", "unity", "unreal", "c#", "3d modeling", "animation", "game design", "gaming"]
    },
    "ar_vr_development": {
        "name": "AR/VR Development",
        "description": "Build immersive augmented and virtual reality experiences",
        "skills": ["unity", "three.js", "a-frame", "ar.js", "c#", "javascript", "3d_graphics", "spatial_computing"],
        "keywords": ["augmented reality", "virtual reality", "ar", "vr", "unity", "three.js", "3d graphics", "immersive"]
    },
    "ui_ux_design": {
        "name": "UI/UX Design",
        "description": "Design user interfaces and experiences for digital products",
        "skills": ["figma", "adobe_xd", "sketch", "prototyping", "user_research", "wireframing", "design_systems", "usability_testing"],
        "keywords": ["ui design", "ux design", "user experience", "figma", "adobe", "prototyping", "wireframes", "design"]
    },
    "digital_marketing": {
        "name": "Digital Marketing",
        "description": "Promote products and services through digital channels",
        "skills": ["seo", "sem", "social_media", "content_marketing", "analytics", "email_marketing", "ppc", "conversion_optimization"],
        "keywords": ["digital marketing", "seo", "sem", "social media", "content marketing", "google analytics", "advertising"]
    }
}

# Comprehensive skill roadmaps
SKILL_ROADMAPS = {
    # Programming Languages
    "python": [
        "Install Python and IDE Setup (VS Code/PyCharm)",
        "Python Syntax and Basic Data Types",
        "Variables, Operators, and Input/Output",
        "Control Flow (if/else, loops)",
        "Functions and Parameters",
        "Data Structures (Lists, Tuples, Dictionaries, Sets)",
        "String Manipulation and Methods",
        "File Handling and I/O Operations",
        "Exception Handling and Debugging",
        "Object-Oriented Programming (Classes, Objects)",
        "Inheritance and Polymorphism",
        "Modules and Packages",
        "Virtual Environments and pip",
        "Working with APIs and JSON",
        "Regular Expressions",
        "Testing with unittest/pytest",
        "Build Real Projects and Portfolio"
    ],
    "javascript": [
        "JavaScript Fundamentals and Syntax",
        "Variables (let, const, var) and Data Types",
        "Operators and Expressions",
        "Control Structures and Loops",
        "Functions (Regular, Arrow, Anonymous)",
        "Scope and Closures",
        "Objects and Arrays",
        "DOM Manipulation",
        "Event Handling and Event Listeners",
        "Asynchronous JavaScript (Callbacks, Promises)",
        "Async/Await and Error Handling",
        "ES6+ Features (Destructuring, Spread, Template Literals)",
        "Modules (Import/Export)",
        "Local Storage and Session Storage",
        "AJAX and Fetch API",
        "Error Handling and Debugging",
        "JavaScript Build Tools and Bundlers"
    ],
    "html": [
        "HTML Document Structure and DOCTYPE",
        "Basic HTML Tags and Elements",
        "Text Formatting and Headings",
        "Links and Navigation",
        "Images and Media Elements",
        "Lists (Ordered, Unordered, Definition)",
        "Tables and Table Structure",
        "Forms and Input Elements",
        "Form Validation Attributes",
        "Semantic HTML5 Elements",
        "Accessibility Best Practices (ARIA)",
        "Meta Tags and SEO Basics",
        "HTML5 APIs (Geolocation, Storage)",
        "Responsive Images and Picture Element"
    ],
    "css": [
        "CSS Syntax and Selectors",
        "Colors, Fonts, and Text Styling",
        "Box Model (Margin, Border, Padding)",
        "Display and Positioning Properties",
        "Flexbox Layout System",
        "CSS Grid Layout",
        "Responsive Design Principles",
        "Media Queries and Breakpoints",
        "CSS Transitions and Animations",
        "CSS Variables (Custom Properties)",
        "Pseudo-classes and Pseudo-elements",
        "CSS Preprocessors (SASS/LESS)",
        "CSS Frameworks (Bootstrap, Tailwind)",
        "Modern CSS Features and Best Practices"
    ],
    "react": [
        "React Fundamentals and JSX",
        "Creating Components (Functional vs Class)",
        "Props and Component Communication",
        "State Management with useState Hook",
        "Event Handling in React",
        "Conditional Rendering Techniques",
        "Rendering Lists and Keys",
        "useEffect Hook and Component Lifecycle",
        "Custom Hooks Creation",
        "Context API for Global State",
        "React Router for Navigation",
        "Form Handling and Controlled Components",
        "Performance Optimization (useMemo, useCallback)",
        "Error Boundaries and Error Handling",
        "Testing React Components",
        "State Management Libraries (Redux, Zustand)"
    ],
    "node": [
        "Node.js Fundamentals and Runtime",
        "NPM Package Management",
        "File System and Path Modules",
        "HTTP Module and Server Creation",
        "Express.js Framework Setup",
        "Routing and Middleware",
        "Request/Response Handling",
        "Static File Serving",
        "Template Engines (EJS, Handlebars)",
        "Database Integration (MongoDB, PostgreSQL)",
        "Authentication and Session Management",
        "RESTful API Development",
        "Error Handling and Logging",
        "Security Best Practices",
        "Testing Node.js Applications",
        "Deployment and Production Setup"
    ],
    "sql": [
        "Database Concepts and Relational Model",
        "SQL Syntax and Basic Queries",
        "Creating and Managing Databases",
        "Data Definition Language (DDL)",
        "Data Manipulation Language (DML)",
        "SELECT Queries and Filtering (WHERE)",
        "Sorting and Limiting Results",
        "Aggregate Functions (COUNT, SUM, AVG)",
        "GROUP BY and HAVING Clauses",
        "Joins (INNER, LEFT, RIGHT, FULL)",
        "Subqueries and Nested Queries",
        "Indexes and Performance Optimization",
        "Stored Procedures and Functions",
        "Triggers and Events",
        "Database Design and Normalization",
        "Advanced SQL and Window Functions"
    ],
    # Add more skills from your original code...
    "pandas": [
        "Pandas Installation and Setup",
        "Series and DataFrame Basics",
        "Reading Data from Various Sources",
        "Data Inspection and Information",
        "Data Selection and Indexing",
        "Data Filtering and Querying",
        "Handling Missing Data",
        "Data Cleaning and Transformation",
        "Groupby Operations and Aggregation",
        "Merging and Joining DataFrames",
        "Pivot Tables and Cross-tabulation",
        "Time Series Data Analysis",
        "Data Visualization with Pandas",
        "Performance Optimization Tips"
    ]
}

# Skills database for matching
ALL_SKILLS = {
    # Programming Languages
    "python": ["python", "py", "django", "flask", "fastapi"],
    "javascript": ["javascript", "js", "node", "nodejs", "react", "vue", "angular"],
    "java": ["java", "spring", "hibernate", "maven", "gradle"],
    "c#": ["c#", "csharp", ".net", "dotnet", "asp.net"],
    "c++": ["c++", "cpp"],
    "c": ["c programming"],
    "php": ["php", "laravel", "symfony", "wordpress"],
    "ruby": ["ruby", "rails", "ruby on rails"],
    "go": ["golang", "go"],
    "rust": ["rust"],
    "swift": ["swift", "ios"],
    "kotlin": ["kotlin", "android"],

    # Web Technologies
    "html": ["html", "html5"],
    "css": ["css", "css3", "sass", "scss", "less"],
    "react": ["react", "reactjs", "jsx"],
    "angular": ["angular", "angularjs"],
    "vue": ["vue", "vuejs"],
    "node": ["node", "nodejs", "express"],
    "express": ["express", "expressjs"],

    # Databases
    "sql": ["sql", "mysql", "postgresql", "sqlite", "oracle", "sql server"],
    "mongodb": ["mongodb", "mongo", "nosql"],
    "redis": ["redis"],
    "elasticsearch": ["elasticsearch", "elastic"],

    # Data Science & ML
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "matplotlib": ["matplotlib"],
    "scikit-learn": ["scikit-learn", "sklearn", "machine learning"],
    "tensorflow": ["tensorflow", "tf"],
    "pytorch": ["pytorch", "torch"],
    "keras": ["keras"],

    # Cloud & DevOps
    "aws": ["aws", "amazon web services", "ec2", "s3", "lambda"],
    "azure": ["azure", "microsoft azure"],
    "gcp": ["gcp", "google cloud", "google cloud platform"],
    "docker": ["docker", "containerization"],
    "kubernetes": ["kubernetes", "k8s"],
    "jenkins": ["jenkins", "ci/cd"],
    "git": ["git", "github", "gitlab", "version control"],

    # Design & Marketing
    "figma": ["figma"],
    "adobe_xd": ["adobe xd", "xd"],
    "photoshop": ["photoshop", "adobe photoshop"],
    "seo": ["seo", "search engine optimization"],
    "sem": ["sem", "search engine marketing", "google ads"],
    "social_media": ["social media", "facebook", "instagram", "twitter", "linkedin"]
}

# Progress tracking
user_progress = {}
navigation_history = []

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_file(filepath):
    """Extract text from uploaded file"""
    try:
        file_ext = filepath.rsplit('.', 1)[1].lower()

        if file_ext == 'txt':
            with open(filepath, 'r', encoding='utf-8') as file:
                return file.read()

        elif file_ext == 'pdf':
            try:
                import PyPDF2
                with open(filepath, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    text = ""
                    for page in reader.pages:
                        text += page.extract_text()
                    return text
            except ImportError:
                # Fallback for when PyPDF2 is not available
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
                    return file.read()

        elif file_ext in ['docx', 'doc']:
            try:
                import docx
                doc = docx.Document(filepath)
                text = ""
                for paragraph in doc.paragraphs:
                    text += paragraph.text + "\n"
                return text
            except ImportError:
                # Fallback for when python-docx is not available
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
                    return file.read()

        return ""
    except Exception as e:
        print(f"Error extracting text: {e}")
        return ""

def extract_skills_from_text(text):
    """Extract skills from resume text"""
    text_lower = text.lower()
    found_skills = {}

    for skill, keywords in ALL_SKILLS.items():
        for keyword in keywords:
            if keyword.lower() in text_lower:
                if skill not in found_skills:
                    found_skills[skill] = 0
                found_skills[skill] += text_lower.count(keyword.lower())

    # Sort skills by frequency
    return dict(sorted(found_skills.items(), key=lambda x: x[1], reverse=True))

def calculate_experience_level(text):
    """Estimate experience level from resume text"""
    text_lower = text.lower()

    # Experience indicators
    experience_indicators = {
        "entry": ["intern", "trainee", "graduate", "fresher", "0 years", "< 1 year", "less than 1 year"],
        "junior": ["1 year", "2 years", "junior", "associate"],
        "mid": ["3 years", "4 years", "5 years", "mid-level", "experienced"],
        "senior": ["senior", "lead", "principal", "architect", "manager", "6+ years", "7 years", "8 years"],
        "expert": ["director", "vp", "chief", "head of", "10+ years", "expert", "specialist"]
    }

    scores = {"entry": 0, "junior": 0, "mid": 0, "senior": 0, "expert": 0}

    for level, keywords in experience_indicators.items():
        for keyword in keywords:
            if keyword in text_lower:
                scores[level] += 1

    # Find experience level with highest score
    max_score_level = max(scores, key=scores.get)

    if scores[max_score_level] == 0:
        return "entry"  # Default to entry level

    return max_score_level

def recommend_career_paths(skills, experience_level):
    """Recommend career paths based on extracted skills and experience"""
    recommendations = []

    for career_id, career_data in CAREER_PATHS.items():
        score = 0
        matching_skills = []

        # Check for keyword matches
        for keyword in career_data["keywords"]:
            for skill in skills:
                if keyword.lower() in skill.lower() or skill.lower() in keyword.lower():
                    score += skills[skill]
                    if skill not in matching_skills:
                        matching_skills.append(skill)

        # Check for direct skill matches
        for required_skill in career_data["skills"]:
            if required_skill in skills:
                score += skills[required_skill] * 2  # Double weight for direct matches
                if required_skill not in matching_skills:
                    matching_skills.append(required_skill)

        if score > 0:
            # Calculate skill gap
            missing_skills = [skill for skill in career_data["skills"] if skill not in skills]
            skill_coverage = (len(career_data["skills"]) - len(missing_skills)) / len(career_data["skills"]) * 100

            recommendations.append({
                "career_id": career_id,
                "career_name": career_data["name"],
                "score": score,
                "matching_skills": matching_skills,
                "missing_skills": missing_skills,
                "skill_coverage": round(skill_coverage, 1),
                "description": career_data["description"]
            })

    # Sort by score (descending)
    recommendations = sorted(recommendations, key=lambda x: x["score"], reverse=True)

    return recommendations[:5]  # Return top 5 recommendations

def load_skills_from_file():
    """Load skills from skills.txt file if it exists"""
    skills = []
    try:
        with open('skills.txt', 'r') as f:
            skills = [skill.strip().lower() for skill in f.readlines() if skill.strip()]
    except FileNotFoundError:
        try:
            with open('skills_vocab.txt', 'r') as f:
                skills = [skill.strip().lower() for skill in f.readlines() if skill.strip()]
        except FileNotFoundError:
            skills = list(SKILL_ROADMAPS.keys())
    return skills

def get_skill_progress(skill):
    """Get progress percentage for a skill (0-100)"""
    return user_progress.get(skill, 0)

def update_skill_progress(skill, progress):
    """Update progress for a skill"""
    user_progress[skill] = min(100, max(0, progress))

@app.route("/")
def index():
    """Main page with resume analyzer and career paths"""
    global navigation_history
    navigation_history = []

    skills = load_skills_from_file()

    return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Career Roadmap with Resume Analyzer</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .hero {
            text-align: center;
            margin-bottom: 40px;
            color: white;
        }

        .hero h1 {
            font-size: 2.8rem;
            font-weight: 700;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }

        .hero p {
            font-size: 1.2rem;
            opacity: 0.9;
            margin-bottom: 30px;
        }

        .main-card {
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .resume-analyzer {
            background: linear-gradient(135deg, #f8f9ff 0%, #e8f0ff 100%);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 40px;
            border: 3px solid #667eea;
        }

        .analyzer-title {
            font-size: 2rem;
            font-weight: 600;
            color: #2d3748;
            margin-bottom: 15px;
            text-align: center;
        }

        .analyzer-subtitle {
            color: #4a5568;
            text-align: center;
            margin-bottom: 30px;
            font-size: 1.1rem;
        }

        .upload-options {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }

        .upload-section {
            text-align: center;
        }

        .file-upload-area {
            border: 3px dashed #667eea;
            border-radius: 15px;
            padding: 40px 20px;
            background: white;
            transition: all 0.3s ease;
            cursor: pointer;
            position: relative;
        }

        .file-upload-area:hover {
            border-color: #5a67d8;
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.2);
        }

        .upload-icon {
            font-size: 3rem;
            color: #667eea;
            margin-bottom: 15px;
        }

        .upload-text {
            font-weight: 600;
            color: #2d3748;
            margin-bottom: 10px;
        }

        .upload-subtext {
            color: #4a5568;
            font-size: 0.9rem;
        }

        .file-input {
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            opacity: 0;
            cursor: pointer;
        }

        .text-input-section {
            background: white;
            border-radius: 15px;
            padding: 30px;
        }

        .text-input-title {
            font-weight: 600;
            color: #2d3748;
            margin-bottom: 15px;
            text-align: center;
        }

        .resume-textarea {
            width: 100%;
            height: 200px;
            padding: 15px;
            border: 2px solid #e2e8f0;
            border-radius: 10px;
            font-size: 14px;
            resize: vertical;
            transition: border-color 0.3s ease;
        }

        .resume-textarea:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }

        .analyze-button {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border: none;
            padding: 15px 40px;
            border-radius: 10px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-top: 20px;
            width: 100%;
        }

        .analyze-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
        }

        .career-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }

        .career-card {
            background: #f8f9ff;
            border: 2px solid #e2e8f0;
            border-radius: 15px;
            padding: 25px;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            color: inherit;
        }

        .career-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(102, 126, 234, 0.2);
            border-color: #667eea;
        }

        .career-title {
            font-size: 1.4rem;
            font-weight: 600;
            color: #2d3748;
            margin-bottom: 10px;
        }

        .career-description {
            color: #4a5568;
            line-height: 1.6;
            margin-bottom: 15px;
        }

        .skill-count {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.9rem;
        }

        .features-section {
            margin-top: 30px;
            padding-top: 30px;
            border-top: 2px solid #e2e8f0;
        }

        .features-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
        }

        .feature-card {
            text-align: center;
            padding: 20px;
            background: #f7fafc;
            border-radius: 10px;
        }

        .feature-icon {
            font-size: 2.5rem;
            margin-bottom: 10px;
        }

        .feature-title {
            font-weight: 600;
            margin-bottom: 10px;
            color: #2d3748;
        }

        .feature-description {
            color: #4a5568;
            font-size: 0.9rem;
        }

        @media (max-width: 768px) {
            .upload-options {
                grid-template-columns: 1fr;
            }

            .hero h1 {
                font-size: 2.2rem;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="hero">
            <h1>🤖 AI Career Roadmap</h1>
            <p>Upload your resume for personalized career recommendations</p>
        </div>

        <div class="main-card">
            <div class="resume-analyzer">
                <h2 class="analyzer-title">📄 Resume Analyzer</h2>
                <p class="analyzer-subtitle">Get personalized career path recommendations based on your experience and skills</p>

                <div class="upload-options">
                    <div class="upload-section">
                        <form action="/analyze_resume" method="post" enctype="multipart/form-data">
                            <div class="file-upload-area">
                                <div class="upload-icon">📁</div>
                                <div class="upload-text">Upload Resume File</div>
                                <div class="upload-subtext">PDF, DOCX, or TXT (Max 16MB)</div>
                                <input type="file" name="resume_file" class="file-input" accept=".pdf,.docx,.doc,.txt" required>
                            </div>
                            <button type="submit" class="analyze-button">🔍 Analyze Resume File</button>
                        </form>
                    </div>

                    <div class="upload-section">
                        <div class="text-input-section">
                            <div class="text-input-title">📝 Paste Resume Text</div>
                            <form action="/analyze_text" method="post">
                                <textarea name="resume_text" class="resume-textarea" 
                                         placeholder="Paste your resume text here...&#10;&#10;Include your:&#10;• Work experience&#10;• Skills and technologies&#10;• Education background&#10;• Projects and achievements" required></textarea>
                                <button type="submit" class="analyze-button">🔍 Analyze Resume Text</button>
                            </form>
                        </div>
                    </div>
                </div>

                <div class="features-section">
                    <div class="features-grid">
                        <div class="feature-card">
                            <div class="feature-icon">🎯</div>
                            <div class="feature-title">Smart Analysis</div>
                            <div class="feature-description">AI-powered skill extraction and career matching</div>
                        </div>
                        <div class="feature-card">
                            <div class="feature-icon">📊</div>
                            <div class="feature-title">Skill Gap Analysis</div>
                            <div class="feature-description">Identify skills to learn for your target career</div>
                        </div>
                        <div class="feature-card">
                            <div class="feature-icon">🗺️</div>
                            <div class="feature-title">Personalized Roadmaps</div>
                            <div class="feature-description">Custom learning paths based on your profile</div>
                        </div>
                        <div class="feature-card">
                            <div class="feature-icon">📈</div>
                            <div class="feature-title">Progress Tracking</div>
                            <div class="feature-description">Monitor your learning journey step by step</div>
                        </div>
                    </div>
                </div>
            </div>

            <h2 style="margin-bottom: 30px; color: #2d3748; font-size: 2rem; text-align: center;">Or Browse Career Paths Directly</h2>

            <div class="career-grid">
                {% for career_id, career in careers.items() %}
                <a href="/career/{{ career_id }}" class="career-card">
                    <div class="career-title">{{ career.name }}</div>
                    <div class="career-description">{{ career.description }}</div>
                    <div class="skill-count">{{ career.skills|length }} skills to master</div>
                </a>
                {% endfor %}
            </div>
        </div>
    </div>
</body>
</html>
    """, careers=CAREER_PATHS)

@app.route("/analyze_resume", methods=['POST'])
def analyze_resume_file():
    """Analyze uploaded resume file"""
    if 'resume_file' not in request.files:
        flash('No file selected')
        return redirect(url_for('index'))

    file = request.files['resume_file']

    if file.filename == '':
        flash('No file selected')
        return redirect(url_for('index'))

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Extract text from file
        text = extract_text_from_file(filepath)

        # Clean up uploaded file
        os.remove(filepath)

        if text:
            return analyze_resume_text(text)
        else:
            flash('Could not extract text from the file. Please try a different format.')
            return redirect(url_for('index'))

    flash('Invalid file format. Please upload PDF, DOCX, or TXT files only.')
    return redirect(url_for('index'))

@app.route("/analyze_text", methods=['POST'])
def analyze_resume_text_route():
    """Analyze pasted resume text"""
    text = request.form.get('resume_text', '')

    if not text.strip():
        flash('Please provide resume text to analyze')
        return redirect(url_for('index'))

    return analyze_resume_text(text)

def analyze_resume_text(text):
    """Core resume analysis function"""
    # Extract skills from text
    skills = extract_skills_from_text(text)

    # Calculate experience level
    experience_level = calculate_experience_level(text)

    # Get career recommendations
    recommendations = recommend_career_paths(skills, experience_level)

    return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Resume Analysis Results</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .main-card {
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .navigation {
            margin-bottom: 30px;
        }

        .nav-button {
            display: inline-block;
            padding: 12px 25px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            margin-right: 15px;
            transition: all 0.3s ease;
            font-weight: 600;
        }

        .nav-button:hover {
            background: #5a67d8;
            transform: translateY(-2px);
        }

        .results-header {
            text-align: center;
            margin-bottom: 40px;
        }

        .results-title {
            font-size: 2.5rem;
            font-weight: 700;
            color: #2d3748;
            margin-bottom: 15px;
        }

        .results-subtitle {
            font-size: 1.2rem;
            color: #4a5568;
        }

        .analysis-summary {
            background: linear-gradient(135deg, #f0fff4 0%, #e6fffa 100%);
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 40px;
            border-left: 5px solid #48bb78;
        }

        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }

        .summary-item {
            text-align: center;
            padding: 20px;
            background: white;
            border-radius: 10px;
        }

        .summary-value {
            font-size: 1.8rem;
            font-weight: 700;
            color: #667eea;
            margin-bottom: 5px;
        }

        .summary-label {
            color: #4a5568;
            font-weight: 500;
        }

        .skills-section {
            margin-bottom: 40px;
        }

        .section-title {
            font-size: 1.8rem;
            font-weight: 600;
            color: #2d3748;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .skills-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
            gap: 10px;
        }

        .skill-tag {
            background: #e2e8f0;
            padding: 10px 15px;
            border-radius: 20px;
            text-align: center;
            font-weight: 500;
            color: #4a5568;
            transition: all 0.2s ease;
        }

        .skill-tag:hover {
            background: #667eea;
            color: white;
            transform: scale(1.05);
        }

        .recommendations-section {
            margin-bottom: 40px;
        }

        .recommendation-card {
            background: #f8f9ff;
            border: 2px solid #e2e8f0;
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
            transition: all 0.3s ease;
        }

        .recommendation-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            border-color: #667eea;
        }

        .recommendation-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }

        .career-name {
            font-size: 1.5rem;
            font-weight: 600;
            color: #2d3748;
        }

        .match-score {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: 600;
        }

        .career-description {
            color: #4a5568;
            margin-bottom: 15px;
            line-height: 1.6;
        }

        .skills-analysis {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 15px;
        }

        .skills-column {
            background: white;
            padding: 15px;
            border-radius: 10px;
        }

        .skills-column h4 {
            margin-bottom: 10px;
            font-weight: 600;
        }

        .matching-skills h4 {
            color: #48bb78;
        }

        .missing-skills h4 {
            color: #ed8936;
        }

        .skills-list {
            font-size: 0.9rem;
            color: #4a5568;
        }

        .coverage-bar {
            width: 100%;
            height: 8px;
            background: #e2e8f0;
            border-radius: 4px;
            overflow: hidden;
            margin-top: 10px;
        }

        .coverage-fill {
            height: 100%;
            background: linear-gradient(90deg, #48bb78, #38a169);
            transition: width 0.3s ease;
        }

        .coverage-text {
            font-size: 0.9rem;
            color: #4a5568;
            margin-top: 5px;
        }

        .explore-button {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            text-decoration: none;
            padding: 12px 25px;
            border-radius: 8px;
            font-weight: 600;
            transition: all 0.3s ease;
            display: inline-block;
        }

        .explore-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
        }

        .no-recommendations {
            text-align: center;
            padding: 40px;
            color: #4a5568;
        }

        @media (max-width: 768px) {
            .skills-analysis {
                grid-template-columns: 1fr;
            }

            .recommendation-header {
                flex-direction: column;
                align-items: start;
                gap: 10px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="main-card">
            <div class="navigation">
                <a href="/" class="nav-button">🏠 Home</a>
                <a href="#" onclick="history.back()" class="nav-button">← Back</a>
            </div>

            <div class="results-header">
                <h1 class="results-title">📊 Resume Analysis Results</h1>
                <p class="results-subtitle">Based on your profile, here are our recommendations</p>
            </div>

            <div class="analysis-summary">
                <div class="summary-grid">
                    <div class="summary-item">
                        <div class="summary-value">{{ skills|length }}</div>
                        <div class="summary-label">Skills Detected</div>
                    </div>
                    <div class="summary-item">
                        <div class="summary-value">{{ experience_level.title() }}</div>
                        <div class="summary-label">Experience Level</div>
                    </div>
                    <div class="summary-item">
                        <div class="summary-value">{{ recommendations|length }}</div>
                        <div class="summary-label">Career Matches</div>
                    </div>
                    <div class="summary-item">
                        <div class="summary-value">{{ "%.0f%%"|format(recommendations[0].skill_coverage if recommendations else 0) }}</div>
                        <div class="summary-label">Best Match</div>
                    </div>
                </div>
            </div>

            {% if skills %}
            <div class="skills-section">
                <h2 class="section-title">🔧 Detected Skills</h2>
                <div class="skills-grid">
                    {% for skill in skills %}
                    <div class="skill-tag">{{ skill.replace('_', ' ').title() }}</div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}

            <div class="recommendations-section">
                <h2 class="section-title">🎯 Career Path Recommendations</h2>

                {% if recommendations %}
                    {% for rec in recommendations %}
                    <div class="recommendation-card">
                        <div class="recommendation-header">
                            <h3 class="career-name">{{ rec.career_name }}</h3>
                            <div class="match-score">{{ "%.0f%%"|format(rec.skill_coverage) }} Match</div>
                        </div>

                        <p class="career-description">{{ rec.description }}</p>

                        <div class="skills-analysis">
                            <div class="skills-column matching-skills">
                                <h4>✅ Your Matching Skills ({{ rec.matching_skills|length }})</h4>
                                <div class="skills-list">
                                    {% if rec.matching_skills %}
                                        {{ rec.matching_skills|join(', ') }}
                                    {% else %}
                                        No direct matches found
                                    {% endif %}
                                </div>
                            </div>

                            <div class="skills-column missing-skills">
                                <h4>📚 Skills to Learn ({{ rec.missing_skills|length }})</h4>
                                <div class="skills-list">
                                    {% if rec.missing_skills %}
                                        {{ rec.missing_skills[:5]|join(', ') }}
                                        {% if rec.missing_skills|length > 5 %} and {{ rec.missing_skills|length - 5 }} more{% endif %}
                                    {% else %}
                                        You have all required skills!
                                    {% endif %}
                                </div>
                            </div>
                        </div>

                        <div class="coverage-bar">
                            <div class="coverage-fill" style="width: {{ rec.skill_coverage }}%"></div>
                        </div>
                        <div class="coverage-text">Skill Coverage: {{ "%.1f%%"|format(rec.skill_coverage) }}</div>

                        <div style="margin-top: 20px;">
                            <a href="/career/{{ rec.career_id }}" class="explore-button">🚀 Explore This Path</a>
                        </div>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="no-recommendations">
                        <h3>No specific career matches found</h3>
                        <p>Try uploading a more detailed resume or explore our career paths directly.</p>
                        <a href="/" class="explore-button" style="margin-top: 20px;">Browse All Careers</a>
                    </div>
                {% endif %}
            </div>
        </div>
    </div>
</body>
</html>
    """, skills=skills, experience_level=experience_level, recommendations=recommendations)

# Include all your existing routes from the previous version
@app.route("/career/<career_id>")
def show_career(career_id):
    """Show skills required for a specific career"""
    global navigation_history

    if career_id not in CAREER_PATHS:
        return redirect(url_for('index'))

    career = CAREER_PATHS[career_id]
    navigation_history = [{"name": "Home", "url": "/"}]

    return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ career.name }} - Career Roadmap</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .main-card {
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .navigation {
            margin-bottom: 30px;
        }

        .nav-button {
            display: inline-block;
            padding: 10px 20px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            margin-right: 10px;
            transition: all 0.3s ease;
        }

        .nav-button:hover {
            background: #5a67d8;
            transform: translateY(-2px);
        }

        .career-header {
            text-align: center;
            margin-bottom: 40px;
        }

        .career-title {
            font-size: 2.5rem;
            font-weight: 700;
            color: #2d3748;
            margin-bottom: 15px;
        }

        .career-description {
            font-size: 1.2rem;
            color: #4a5568;
            line-height: 1.6;
            max-width: 600px;
            margin: 0 auto;
        }

        .skills-section {
            margin-top: 40px;
        }

        .section-title {
            font-size: 1.8rem;
            font-weight: 600;
            margin-bottom: 25px;
            color: #2d3748;
            text-align: center;
        }

        .skills-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px;
        }

        .skill-card {
            background: #f8f9ff;
            border: 2px solid #e2e8f0;
            border-radius: 15px;
            padding: 25px;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            color: inherit;
            position: relative;
        }

        .skill-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(102, 126, 234, 0.2);
            border-color: #667eea;
        }

        .skill-name {
            font-size: 1.3rem;
            font-weight: 600;
            color: #2d3748;
            margin-bottom: 10px;
            text-transform: capitalize;
        }

        .skill-progress {
            margin-bottom: 15px;
        }

        .progress-bar {
            width: 100%;
            height: 8px;
            background: #e2e8f0;
            border-radius: 4px;
            overflow: hidden;
        }

        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            transition: width 0.3s ease;
        }

        .progress-text {
            font-size: 0.9rem;
            color: #4a5568;
            margin-top: 5px;
        }

        .skill-status {
            position: absolute;
            top: 15px;
            right: 15px;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #e2e8f0;
        }

        .skill-status.completed {
            background: #48bb78;
        }

        .skill-status.in-progress {
            background: #ed8936;
        }

        .overall-progress {
            background: #f7fafc;
            padding: 20px;
            border-radius: 15px;
            margin-bottom: 30px;
            text-align: center;
        }

        .overall-progress h3 {
            color: #2d3748;
            margin-bottom: 15px;
        }

        .overall-bar {
            width: 100%;
            height: 12px;
            background: #e2e8f0;
            border-radius: 6px;
            overflow: hidden;
            margin-bottom: 10px;
        }

        .overall-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            transition: width 0.3s ease;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="main-card">
            <div class="navigation">
                <a href="/" class="nav-button">🏠 Home</a>
            </div>

            <div class="career-header">
                <h1 class="career-title">{{ career.name }}</h1>
                <p class="career-description">{{ career.description }}</p>
            </div>

            <div class="overall-progress">
                <h3>Overall Progress: {{ overall_progress }}%</h3>
                <div class="overall-bar">
                    <div class="overall-fill" style="width: {{ overall_progress }}%"></div>
                </div>
                <p>{{ completed_skills }}/{{ total_skills }} skills mastered</p>
            </div>

            <div class="skills-section">
                <h2 class="section-title">Skills to Master ({{ career.skills|length }})</h2>
                <div class="skills-grid">
                    {% for skill in career.skills %}
                    <a href="/skill/{{ skill }}?from=career/{{ career_id }}" class="skill-card">
                        <div class="skill-status {% if progress[skill] == 100 %}completed{% elif progress[skill] > 0 %}in-progress{% endif %}"></div>
                        <div class="skill-name">{{ skill.replace('_', ' ').title() }}</div>
                        <div class="skill-progress">
                            <div class="progress-bar">
                                <div class="progress-fill" style="width: {{ progress[skill] }}%"></div>
                            </div>
                            <div class="progress-text">{{ progress[skill] }}% Complete</div>
                        </div>
                    </a>
                    {% endfor %}
                </div>
            </div>
        </div>
    </div>
</body>
</html>
    """, career=career, career_id=career_id, progress={skill: get_skill_progress(skill) for skill in career['skills']}, 
    overall_progress=int(sum(get_skill_progress(skill) for skill in career['skills']) / len(career['skills'])),
    completed_skills=sum(1 for skill in career['skills'] if get_skill_progress(skill) == 100),
    total_skills=len(career['skills']))

@app.route("/skill/<skill_name>")
def show_skill(skill_name):
    """Show detailed roadmap for a specific skill"""
    global navigation_history

    # Get the referring page
    from_page = request.args.get('from', '')

    if skill_name not in SKILL_ROADMAPS:
        return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Skill Not Found</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
        }

        .error-container {
            text-align: center;
            background: rgba(255,255,255,0.1);
            padding: 40px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
        }

        .nav-button {
            display: inline-block;
            padding: 10px 20px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            margin-top: 20px;
            transition: background 0.3s ease;
        }

        .nav-button:hover {
            background: #5a67d8;
        }
    </style>
</head>
<body>
    <div class="error-container">
        <h1>Skill Not Found</h1>
        <p>The skill "{{ skill_name }}" doesn't have a roadmap yet.</p>
        <a href="/" class="nav-button">🏠 Back to Home</a>
    </div>
</body>
</html>
        """, skill_name=skill_name.title())

    # Update navigation history
    if from_page:
        if from_page.startswith('career/'):
            career_id = from_page.split('/')[1]
            if career_id in CAREER_PATHS:
                navigation_history = [
                    {"name": "Home", "url": "/"},
                    {"name": CAREER_PATHS[career_id]['name'], "url": f"/career/{career_id}"}
                ]
        else:
            navigation_history = [{"name": "Home", "url": "/"}]
    else:
        navigation_history = [{"name": "Home", "url": "/"}]

    roadmap = SKILL_ROADMAPS[skill_name]
    progress = get_skill_progress(skill_name)
    completed_steps = int((progress / 100) * len(roadmap))

    return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ skill_name.title() }} Roadmap</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }

        .container {
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
        }

        .main-card {
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .navigation {
            margin-bottom: 20px;
        }

        .nav-button {
            display: inline-block;
            padding: 10px 20px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            margin-right: 10px;
            transition: all 0.3s ease;
        }

        .nav-button:hover {
            background: #5a67d8;
            transform: translateY(-2px);
        }

        .skill-header {
            text-align: center;
            margin-bottom: 40px;
        }

        .skill-title {
            font-size: 2.5rem;
            font-weight: 700;
            color: #2d3748;
            margin-bottom: 20px;
        }

        .progress-section {
            background: #f7fafc;
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 40px;
            text-align: center;
        }

        .progress-title {
            font-size: 1.2rem;
            color: #2d3748;
            margin-bottom: 15px;
        }

        .progress-bar {
            width: 100%;
            height: 12px;
            background: #e2e8f0;
            border-radius: 6px;
            overflow: hidden;
            margin-bottom: 15px;
        }

        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            transition: width 0.3s ease;
        }

        .progress-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }

        .stat-card {
            background: white;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
        }

        .stat-number {
            font-size: 2rem;
            font-weight: 700;
            color: #667eea;
        }

        .stat-label {
            font-size: 0.9rem;
            color: #4a5568;
        }

        .roadmap-section {
            margin-top: 40px;
        }

        .section-title {
            font-size: 1.8rem;
            font-weight: 600;
            margin-bottom: 30px;
            color: #2d3748;
            text-align: center;
        }

        .roadmap-list {
            list-style: none;
        }

        .roadmap-item {
            display: flex;
            align-items: flex-start;
            margin-bottom: 20px;
            padding: 20px;
            background: #f8f9ff;
            border-radius: 15px;
            border-left: 4px solid #e2e8f0;
            cursor: pointer;
            transition: all 0.3s ease;
        }

        .roadmap-item:hover {
            transform: translateX(5px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }

        .roadmap-item.completed {
            border-left-color: #48bb78;
            background: #f0fff4;
        }

        .roadmap-item.current {
            border-left-color: #ed8936;
            background: #fffbf0;
        }

        .step-number {
            display: flex;
            align-items: center;
            justify-content: center;
            width: 35px;
            height: 35px;
            border-radius: 50%;
            background: #e2e8f0;
            color: #4a5568;
            font-weight: 600;
            margin-right: 20px;
            flex-shrink: 0;
        }

        .roadmap-item.completed .step-number {
            background: #48bb78;
            color: white;
        }

        .roadmap-item.current .step-number {
            background: #ed8936;
            color: white;
        }

        .step-content {
            flex: 1;
        }

        .step-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: #2d3748;
            line-height: 1.4;
        }

        .step-checkbox {
            margin-left: auto;
            width: 20px;
            height: 20px;
            cursor: pointer;
        }

        .control-buttons {
            margin-top: 30px;
            text-align: center;
            padding-top: 30px;
            border-top: 2px solid #e2e8f0;
        }

        .control-button {
            display: inline-block;
            padding: 12px 25px;
            margin: 0 10px;
            border-radius: 8px;
            text-decoration: none;
            transition: all 0.3s ease;
            font-weight: 600;
        }

        .btn-primary {
            background: #667eea;
            color: white;
        }

        .btn-primary:hover {
            background: #5a67d8;
            transform: translateY(-2px);
        }

        .btn-secondary {
            background: #e2e8f0;
            color: #4a5568;
        }

        .btn-secondary:hover {
            background: #cbd5e0;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="main-card">
            <div class="navigation">
                {% if navigation_history %}
                    {% for item in navigation_history %}
                        <a href="{{ item.url }}" class="nav-button">
                            {% if loop.index == 1 %}🏠{% else %}←{% endif %} {{ item.name }}
                        </a>
                    {% endfor %}
                {% else %}
                    <a href="/" class="nav-button">🏠 Home</a>
                {% endif %}
            </div>

            <div class="skill-header">
                <h1 class="skill-title">{{ skill_name.replace('_', ' ').title() }} Mastery Path</h1>
            </div>

            <div class="progress-section">
                <h3 class="progress-title">Your Progress: {{ progress }}%</h3>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {{ progress }}%"></div>
                </div>

                <div class="progress-stats">
                    <div class="stat-card">
                        <div class="stat-number">{{ completed_steps }}</div>
                        <div class="stat-label">Completed</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{{ total_steps }}</div>
                        <div class="stat-label">Total Steps</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{{ remaining_steps }}</div>
                        <div class="stat-label">Remaining</div>
                    </div>
                </div>
            </div>

            <div class="roadmap-section">
                <h2 class="section-title">Learning Path ({{ total_steps }} Steps)</h2>
                <ul class="roadmap-list">
                    {% for step in roadmap %}
                    <li class="roadmap-item {% if loop.index <= completed_steps %}completed{% elif loop.index == completed_steps + 1 %}current{% endif %}"
                        onclick="toggleStep('{{ skill_name }}', {{ loop.index }}, {{ total_steps }})">
                        <div class="step-number">
                            {% if loop.index <= completed_steps %}
                                ✓
                            {% else %}
                                {{ loop.index }}
                            {% endif %}
                        </div>
                        <div class="step-content">
                            <div class="step-title">{{ step }}</div>
                        </div>
                        <input type="checkbox" class="step-checkbox" 
                               {% if loop.index <= completed_steps %}checked{% endif %}
                               onchange="toggleStep('{{ skill_name }}', {{ loop.index }}, {{ total_steps }})">
                    </li>
                    {% endfor %}
                </ul>
            </div>

            <div class="control-buttons">
                <a href="/reset_progress/{{ skill_name }}" class="control-button btn-secondary">🔄 Reset Progress</a>
                <a href="/mark_complete/{{ skill_name }}" class="control-button btn-primary">✅ Mark as Complete</a>
            </div>
        </div>
    </div>

    <script>
        function toggleStep(skill, stepIndex, totalSteps) {
            const newProgress = Math.round((stepIndex / totalSteps) * 100);

            fetch(`/update_progress/${skill}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ progress: newProgress })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    location.reload();
                }
            })
            .catch(error => {
                console.error('Error:', error);
            });
        }
    </script>
</body>
</html>
    """, skill_name=skill_name, roadmap=roadmap, progress=progress, 
    completed_steps=completed_steps, total_steps=len(roadmap),
    remaining_steps=len(roadmap) - completed_steps,
    navigation_history=navigation_history)

@app.route("/update_progress/<skill>", methods=['POST'])
def update_progress_api(skill):
    """API endpoint to update skill progress"""
    try:
        data = request.get_json()
        progress = data.get('progress', 0)
        update_skill_progress(skill, progress)
        return jsonify({"success": True, "progress": progress})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/reset_progress/<skill>")
def reset_progress_api(skill):
    """Reset progress for a skill"""
    update_skill_progress(skill, 0)
    return redirect(request.referrer or url_for('index'))

@app.route("/mark_complete/<skill>")
def mark_complete(skill):
    """Mark a skill as 100% complete"""
    update_skill_progress(skill, 100)
    return redirect(request.referrer or url_for('index'))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
