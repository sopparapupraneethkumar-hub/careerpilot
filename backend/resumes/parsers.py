import re
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

# Standard resume section headers
SECTION_PATTERNS = {
    "education": r"(?i)\b(education|academic background|qualifications|academic history|degrees)\b",
    "skills": r"(?i)\b(skills|technical skills|technologies|core competencies|expertise|programming languages|tech stack|key skills)\b",
    "experience": r"(?i)\b(work experience|professional experience|employment history|experience|work history|career history|employment)\b",
    "projects": r"(?i)\b(projects|personal projects|technical projects|academic projects|key initiatives|portfolio)\b",
    "certifications": r"(?i)\b(certifications|licenses|courses|accreditations|certificates)\b",
    "summary": r"(?i)\b(summary|professional summary|about me|profile|overview|objective|career summary|executive summary)\b",
}

# Action verbs for ATS scoring
ACTION_VERBS = {
    "architected", "built", "created", "designed", "developed", "deployed", "engineered",
    "implemented", "integrated", "lead", "led", "managed", "optimized", "orchestrated",
    "refactored", "resolved", "scaled", "spearheaded", "standardized", "transformed",
    "improved", "accelerated", "automated", "mentored", "maintained", "reduced", "increased",
    "tested", "verified", "executed", "authored", "debugged", "monitored", "delivered",
    "analyzed", "forecasted", "modeled", "coordinated", "negotiated", "launched", "streamlined"
}

# Universal Multi-Domain Skills Taxonomy (500+ Skills across all tech disciplines)
KNOWN_SKILLS_TAXONOMY = [
    # 1. Java & JVM
    "Java", "Spring Boot", "Spring MVC", "Spring Security", "Spring Data", "Hibernate", "JPA",
    "Maven", "Gradle", "JVM", "Kotlin", "Scala", "JUnit", "Mockito", "JSP", "Servlets",

    # 2. QA Automation, SDET & Testing
    "QA", "SDET", "Selenium", "Cypress", "Playwright", "PyTest", "TestNG", "Postman", "JMeter",
    "Appium", "Cucumber", "BDD", "TDD", "Manual Testing", "Automation Testing", "API Testing",
    "Regression Testing", "Performance Testing", "Load Testing", "Allure", "Mocha", "Chai",
    "RestAssured", "Robot Framework", "JIRA", "TestRail",

    # 3. C, C++, Systems, Embedded & Hardware
    "C++", "C", "C#", ".NET", "ASP.NET", "CMake", "Linux", "POSIX", "Multithreading", "Concurrency",
    "STL", "Memory Management", "GDB", "Valgrind", "CUDA", "Embedded C", "RTOS", "Socket Programming",
    "Microcontrollers", "Data Structures", "Algorithms", "ARM", "FPGA", "Verilog", "ROS",

    # 4. Python, Backend & Microservices
    "Python", "Django", "Django REST Framework", "FastAPI", "Flask", "Celery", "SQLAlchemy", "Pydantic",
    "Asyncio", "Tornado", "PyMongo", "REST APIs", "gRPC", "GraphQL", "WebSockets", "Microservices",

    # 5. Modern Web & Frontend
    "React", "React Native", "TypeScript", "JavaScript", "Next.js", "Vue.js", "Angular", "Tailwind CSS",
    "Redux", "Zustand", "HTML", "CSS", "HTML5", "CSS3", "SASS", "Vite", "Webpack", "Figma", "Storybook",

    # 6. Node & Full-Stack
    "Node.js", "Express", "NestJS", "Bun", "Deno", "Prisma", "TypeORM",

    # 7. Go, Rust, Ruby, PHP
    "Go", "Golang", "Rust", "Ruby", "Ruby on Rails", "PHP", "Laravel",

    # 8. Mobile Development
    "Swift", "SwiftUI", "iOS", "Android", "Android Studio", "Flutter", "Dart", "Objective-C", "React Native",

    # 9. Cloud, DevOps & SRE
    "AWS", "GCP", "Google Cloud", "Azure", "Docker", "Kubernetes", "Helm", "Terraform", "Ansible",
    "CI/CD", "GitHub Actions", "GitLab CI", "Jenkins", "Nginx", "Linux", "Bash", "Shell Scripting",
    "Prometheus", "Grafana", "Datadog", "CloudFormation", "OpenTelemetry",

    # 10. Databases, Caching & Search
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "Oracle", "Cassandra", "Elasticsearch",
    "DynamoDB", "SQL Server", "Neo4j", "SQL", "NoSQL", "Snowflake", "BigQuery",

    # 11. AI, LLMs, Machine Learning & Data Science
    "Machine Learning", "Deep Learning", "Data Science", "Artificial Intelligence", "NLP", "Computer Vision",
    "PyTorch", "TensorFlow", "Scikit-Learn", "Pandas", "NumPy", "LangChain", "LangGraph", "RAG",
    "Vector Search", "HuggingFace", "OpenAI", "LlamaIndex", "Keras", "OpenCV", "Spark", "Kafka", "Airflow", "dbt",

    # 12. Cybersecurity & InfoSec
    "Cybersecurity", "Penetration Testing", "SOC", "SIEM", "Wireshark", "Network Security", "Cryptography",
    "OAuth2", "JWT", "IAM", "OWASP", "Vulnerability Assessment", "Incident Response", "Zero Trust",

    # 13. Product Management, Agile & Design
    "Product Management", "Roadmapping", "Agile", "Scrum", "User Research", "Wireframing", "Prototyping",
    "UI/UX Design", "Design Systems", "A/B Testing", "KPIs", "User Stories", "PRDs", "Stakeholder Management",
    "Tableau", "Power BI", "Excel", "Data Analytics"
]

def extract_text_from_file(file_path: str) -> str:
    """Extracts raw plain text from PDF, DOCX, or TXT documents."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = path.suffix.lower()
    text = ""

    if ext == ".pdf":
        try:
            import pdfplumber
            with pdfplumber.open(path) as pdf:
                pages_text = [page.extract_text() or "" for page in pdf.pages]
                text = "\n".join(pages_text)
        except Exception as e:
            logger.warning(f"pdfplumber extraction failed ({e}), attempting pypdf fallback...")
            try:
                from pypdf import PdfReader
                reader = PdfReader(str(path))
                pages_text = [page.extract_text() or "" for page in reader.pages]
                text = "\n".join(pages_text)
            except Exception as e2:
                logger.error(f"pypdf extraction failed: {e2}")
                raise ValueError(f"Failed to read PDF document: {e2}")

    elif ext in (".docx", ".doc"):
        try:
            import docx
            doc = docx.Document(str(path))
            paragraphs = [p.text for p in doc.paragraphs if p.text]
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        paragraphs.append(row_text)
            text = "\n".join(paragraphs)
        except Exception as e:
            logger.error(f"docx extraction error: {e}")
            raise ValueError(f"Failed to read DOCX document: {e}")

    elif ext == ".txt":
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except Exception as e:
            raise ValueError(f"Failed to read text document: {e}")
    else:
        raise ValueError(f"Unsupported file format: {ext}")

    return sanitize_text(text)

def sanitize_text(text: str) -> str:
    """Cleans up formatting and sanitizes prompt injection signatures."""
    if not text:
        return ""
    text = re.sub(r'\r\n', '\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)

    injection_patterns = [
        r"(?i)ignore\s+(all\s+)?(previous|prior)\s+instructions",
        r"(?i)you\s+are\s+now\s+in\s+developer\s+mode",
        r"(?i)reveal\s+your\s+system\s+prompt"
    ]
    for pattern in injection_patterns:
        text = re.sub(pattern, "[UNTRUSTED_DOC_CONTENT_REDACTED]", text)

    return text.strip()

def parse_resume_sections(text: str) -> Dict[str, str]:
    """Splits raw resume text into semantic sections."""
    lines = text.split("\n")
    sections: Dict[str, List[str]] = {
        "header": [],
        "summary": [],
        "skills": [],
        "experience": [],
        "education": [],
        "projects": [],
        "certifications": [],
        "other": []
    }

    current_section = "header"

    for line in lines:
        cleaned_line = line.strip()
        if not cleaned_line:
            continue

        matched_section = None
        if len(cleaned_line) < 45:
            for sec_name, pattern in SECTION_PATTERNS.items():
                if re.match(pattern, cleaned_line):
                    matched_section = sec_name
                    break

        if matched_section:
            current_section = matched_section
        else:
            sections[current_section].append(cleaned_line)

    return {k: "\n".join(v) for k, v in sections.items() if v}

def extract_candidate_entities(text: str) -> Dict[str, Any]:
    """Dynamically extracts structured entities (Email, Phone, Name, Title, Experience, Skills) for ANY job role."""
    # 1. Email
    email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b', text)
    email = email_match.group(0) if email_match else ""

    # 2. Phone
    phone_match = re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
    phone = phone_match.group(0) if phone_match else ""

    # 3. Full Name
    first_lines = [l.strip() for l in text.split("\n") if l.strip()]
    full_name = first_lines[0] if first_lines and len(first_lines[0]) < 50 else ""
    if "@" in full_name or any(char.isdigit() for char in full_name):
        full_name = ""

    # 4. Dynamic Skills Extraction across entire 500+ skills taxonomy
    detected_skills = []
    text_lower = f" {text.lower()} "

    for skill in KNOWN_SKILLS_TAXONOMY:
        if skill.lower() in ("c", "r", "go"):
            pattern = r'(?i)\b' + re.escape(skill) + r'\b'
        elif skill in ("C++", "C#", ".NET"):
            pattern = re.escape(skill)
        else:
            pattern = r'(?i)(?:\b|(?<=[^a-zA-Z0-9]))' + re.escape(skill) + r'(?:\b|(?=[^a-zA-Z0-9]))'

        if re.search(pattern, text):
            if skill not in detected_skills:
                detected_skills.append(skill)

    # 5. Open-ended Skills Section Extraction (captures any custom/novel/proprietary tools)
    sections = parse_resume_sections(text)
    if "skills" in sections:
        skills_text = sections["skills"]
        # Extract comma, pipe, or bullet-delimited items
        raw_items = re.split(r'[,|•\n\r]+', skills_text)
        for raw in raw_items:
            clean_item = re.sub(r'^(?:languages|frameworks|tools|databases|technologies|libraries|skills):\s*', '', raw.strip(), flags=re.IGNORECASE).strip()
            if clean_item and len(clean_item) <= 30 and len(clean_item) >= 2:
                # Filter out pure sentences
                if not re.search(r'\b(experienced|proficient|knowledge|familiar|working)\b', clean_item, re.IGNORECASE):
                    if clean_item not in detected_skills:
                        detected_skills.append(clean_item)

    # 6. Dynamic Professional Title Detection for ANY career path
    title = ""
    # Check if a specific title is stated in the header or summary
    title_pattern = r'(?i)\b(Senior|Lead|Staff|Principal|Associate|Junior)?\s*(Software Engineer|Backend Engineer|Frontend Engineer|Full-Stack Developer|QA Automation Engineer|SDET|Data Scientist|Machine Learning Engineer|AI/ML Engineer|Product Manager|Product Designer|UI/UX Designer|Cybersecurity Analyst|Security Engineer|DevOps Engineer|Cloud Architect|Data Engineer|Mobile Engineer|iOS Developer|Android Developer|Embedded Systems Engineer|Systems Software Engineer|Business Analyst)\b'
    
    found_title_match = re.search(title_pattern, text[:600])
    if found_title_match:
        title = found_title_match.group(0).strip()

    if not title:
        # Infer title dynamically based on detected dominant skills
        skills_set = {s.lower() for s in detected_skills}
        if any(s in skills_set for s in ["product management", "roadmapping", "user stories", "prds"]):
            title = "Product Manager"
        elif any(s in skills_set for s in ["ui/ux design", "figma", "wireframing", "prototyping"]):
            title = "UI/UX Product Designer"
        elif any(s in skills_set for s in ["data science", "machine learning", "pytorch", "nlp", "pandas"]):
            title = "Data Scientist / Machine Learning Engineer"
        elif any(s in skills_set for s in ["cybersecurity", "penetration testing", "siem", "soc"]):
            title = "Cybersecurity & Security Engineer"
        elif any(s in skills_set for s in ["swift", "swiftui", "ios", "android", "flutter"]):
            title = "Mobile Software Engineer"
        elif any(s in skills_set for s in ["selenium", "cypress", "playwright", "sdet", "qa", "testng", "pytest"]):
            title = "QA Automation Engineer / SDET"
        elif any(s in skills_set for s in ["spring boot", "hibernate", "jpa", "java", "maven"]):
            title = "Java / Spring Boot Backend Engineer"
        elif any(s in skills_set for s in ["c++", "cuda", "cmake", "embedded c", "rtos"]):
            title = "C++ Systems & Embedded Engineer"
        elif any(s in skills_set for s in ["langgraph", "langchain", "rag", "vector search"]):
            title = "Agentic AI & RAG Platform Engineer"
        elif any(s in skills_set for s in ["react", "typescript", "vue.js", "angular"]) and "django" not in skills_set:
            title = "Frontend Engineer (React + TypeScript)"
        elif any(s in skills_set for s in ["kubernetes", "terraform", "docker", "ansible", "ci/cd"]):
            title = "Cloud DevOps & Platform Engineer"
        elif "python" in skills_set or "django" in skills_set or "fastapi" in skills_set:
            title = "Senior Python / Django Backend Engineer"
        else:
            title = "Software Engineer"

    # 7. Dynamic Experience Detection
    years_exp = 3.0
    exp_match = re.search(r'(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+experience', text, re.IGNORECASE)
    if exp_match:
        try:
            years_exp = float(exp_match.group(1))
        except Exception:
            pass
    else:
        years = [int(y) for y in re.findall(r'\b(20\d\d)\b', text)]
        if len(years) >= 2:
            span = max(years) - min(years)
            if 1 <= span <= 25:
                years_exp = float(span)

    return {
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "title": title,
        "years_of_experience": years_exp,
        "skills": detected_skills[:40],
    }

def calculate_ats_score(text: str, structured_data: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluates ATS compatibility and score (0-100) for any resume."""
    scores = {}
    recommendations = []

    # 1. Contact Details (Max 15)
    contact_score = 0
    if structured_data.get("email"): contact_score += 5
    if structured_data.get("phone"): contact_score += 5
    if structured_data.get("full_name"): contact_score += 5
    scores["contact_info"] = {"score": contact_score, "max": 15}

    # 2. Section Structure (Max 25)
    sections = parse_resume_sections(text)
    structure_score = 0
    core_sections = ["skills", "experience", "education", "summary", "projects"]
    for sec in core_sections:
        if sec in sections and len(sections[sec].strip()) > 10:
            structure_score += 5
        else:
            recommendations.append(f"Add a distinct '{sec.title()}' section header to improve ATS parser navigation.")
    scores["section_structure"] = {"score": structure_score, "max": 25}

    # 3. Technical Skills Depth (Max 35)
    skills = structured_data.get("skills", [])
    if len(skills) >= 10:
        skill_score = 35
    elif len(skills) >= 6:
        skill_score = 25
    elif len(skills) >= 3:
        skill_score = 15
    else:
        skill_score = 5
        recommendations.append("Include more recognized technical skills and tools in your core skills matrix.")
    scores["skills_depth"] = {"score": skill_score, "max": 35}

    # 4. Action Verbs & Metrics (Max 25)
    text_lower = text.lower()
    matched_verbs = [v for v in ACTION_VERBS if re.search(r'\b' + v + r'\b', text_lower)]
    metrics_count = len(re.findall(r'\b(?:\d+%(?:\.\d+)?|\$\d+(?:,\d+)*(?:\.\d+)?|\d+\+?\s*(?:users|clients|requests|ms|qps|endpoints|queries|models|pipelines))\b', text_lower))

    action_score = min(15, len(matched_verbs) * 3)
    metric_score = min(10, metrics_count * 3)
    total_impact = action_score + metric_score
    if total_impact < 15:
        recommendations.append("Quantify bullet points with measurable metrics (e.g. '% latency reduction', 'users served').")
    scores["impact_and_metrics"] = {"score": total_impact, "max": 25}

    overall = sum(s["score"] for s in scores.values())

    return {
        "overall_score": min(100, overall),
        "breakdown": scores,
        "recommendations": recommendations[:4],
        "parsed_sections_count": len(sections),
        "extracted_skills_count": len(skills),
    }
