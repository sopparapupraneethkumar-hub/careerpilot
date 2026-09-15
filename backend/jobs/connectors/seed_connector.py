from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from jobs.connectors.base import BaseJobConnector

SAMPLE_JOBS_MARKET = [
    # 1. PYTHON / DJANGO / BACKEND
    {
        "external_id": "seed-job-001",
        "title": "Senior Python / Django Backend Engineer",
        "company": "Stripe",
        "location": "San Francisco, CA / Remote",
        "salary": "$160,000 - $195,000",
        "experience": "3-6 years",
        "employment_type": "Full-Time",
        "industry": "Financial Infrastructure",
        "description": "We are seeking a senior backend engineer to architect mission-critical payment processing REST APIs and financial ledger infrastructure. You will design scalable database schemas with PostgreSQL and MongoDB, optimize asynchronous Celery task queues, and maintain containerized microservices.",
        "required_skills": ["Python", "Django", "PostgreSQL", "REST APIs", "Docker", "Git"],
        "preferred_skills": ["FastAPI", "Redis", "Celery", "AWS", "Kubernetes"],
        "responsibilities": [
            "Architect and maintain high-reliability Python/Django transaction and payment API services.",
            "Design database schemas and query indexing strategies for high throughput and ACID compliance.",
            "Collaborate with product and infrastructure engineers on low-latency microservices.",
            "Implement automated testing, CI/CD pipelines, and observability monitoring."
        ],
        "qualifications": [
            "Bachelor's degree in Computer Science, Software Engineering, or equivalent practical experience.",
            "3+ years of professional backend development using Python and Django/FastAPI.",
            "Demonstrated experience with PostgreSQL, relational modeling, and Redis caching."
        ],
        "application_url": "https://jobs.lever.co/stripe/careers-backend-python",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 2. JAVA / SPRING BOOT / ENTERPRISE
    {
        "external_id": "seed-job-002",
        "title": "Senior Java & Spring Boot Software Engineer",
        "company": "Amazon AWS",
        "location": "Seattle, WA / Remote",
        "salary": "$165,000 - $205,000",
        "experience": "4-7 years",
        "employment_type": "Full-Time",
        "industry": "Cloud Infrastructure",
        "description": "Join AWS Cloud Services to build distributed cloud control planes and high-throughput microservices using modern Java, Spring Boot, Hibernate, and AWS serverless technologies.",
        "required_skills": ["Java", "Spring Boot", "Microservices", "REST APIs", "SQL", "Git", "AWS"],
        "preferred_skills": ["Hibernate", "JPA", "Kafka", "Docker", "Kubernetes", "Redis", "Maven"],
        "responsibilities": [
            "Design, implement, and maintain enterprise microservices in Java 17/21 and Spring Boot.",
            "Build event-driven data streaming architectures with Apache Kafka and AWS SQS.",
            "Optimize database read/write throughput on Aurora PostgreSQL and DynamoDB."
        ],
        "qualifications": [
            "4+ years of professional software engineering experience primarily in Java.",
            "Deep proficiency in Spring Framework (Spring Boot, Spring Security, Spring Data JPA)."
        ],
        "application_url": "https://www.amazon.jobs/en/jobs/aws-senior-java-engineer",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 3. QA AUTOMATION / SDET
    {
        "external_id": "seed-job-003",
        "title": "Lead QA Automation Engineer / SDET",
        "company": "Netflix",
        "location": "Los Gatos, CA / Remote",
        "salary": "$150,000 - $185,000",
        "experience": "3-6 years",
        "employment_type": "Full-Time",
        "industry": "Streaming Media & Technology",
        "description": "Netflix is looking for a Lead QA Automation Engineer / SDET to architect end-to-end automated testing frameworks across our web, mobile, and streaming backend infrastructure using Cypress, Playwright, Selenium, and PyTest.",
        "required_skills": ["QA", "SDET", "Selenium", "Cypress", "Playwright", "PyTest", "CI/CD", "Git", "REST APIs"],
        "preferred_skills": ["Python", "JavaScript", "TypeScript", "Postman", "JMeter", "Docker", "TestNG"],
        "responsibilities": [
            "Architect and scale automated UI, API, and performance testing frameworks from scratch.",
            "Integrate automated regression suites with GitHub Actions and Jenkins CI/CD pipelines."
        ],
        "qualifications": [
            "3+ years in Software Quality Assurance, Test Automation, or SDET engineering.",
            "Strong programming skills in Python or JavaScript/TypeScript."
        ],
        "application_url": "https://jobs.netflix.com/jobs/lead-sdet-automation",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 4. C++ / SYSTEMS & LOW-LATENCY
    {
        "external_id": "seed-job-004",
        "title": "C++ Systems & Embedded Software Engineer",
        "company": "NVIDIA",
        "location": "Santa Clara, CA / Remote",
        "salary": "$170,000 - $215,000",
        "experience": "3-6 years",
        "employment_type": "Full-Time",
        "industry": "Semiconductors & GPU Computing",
        "description": "Design and optimize high-performance low-latency C++ software libraries for GPU acceleration, CUDA runtime drivers, and distributed hardware telemetry.",
        "required_skills": ["C++", "Linux", "Multithreading", "Data Structures", "Algorithms", "Git", "CMake"],
        "preferred_skills": ["CUDA", "C", "Python", "GDB", "Memory Management", "STL", "Docker"],
        "responsibilities": [
            "Develop ultra-high-performance runtime components in modern C++ (C++17/20).",
            "Profile and optimize memory bandwidth, lock contention, and cache hierarchies."
        ],
        "qualifications": [
            "Degree in Computer Science, Computer Engineering, or related technical field.",
            "3+ years of professional modern C++ development experience."
        ],
        "application_url": "https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite/job/cpp-systems-engineer",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 5. DATA SCIENCE & MACHINE LEARNING
    {
        "external_id": "seed-job-005",
        "title": "Senior Data Scientist & Machine Learning Engineer",
        "company": "Anthropic",
        "location": "San Francisco, CA / Remote",
        "salary": "$185,000 - $240,000",
        "experience": "3-6 years",
        "employment_type": "Full-Time",
        "industry": "AI Safety & Foundation Models",
        "description": "Conduct deep exploratory data analysis, train predictive ML models, fine-tune transformer models with PyTorch, and evaluate alignment metrics on massive multimodal datasets.",
        "required_skills": ["Python", "Data Science", "Machine Learning", "PyTorch", "Pandas", "NumPy", "SQL", "Scikit-Learn"],
        "preferred_skills": ["Deep Learning", "NLP", "HuggingFace", "Spark", "Docker", "AWS"],
        "responsibilities": [
            "Develop and validate complex machine learning models and statistical benchmarks.",
            "Analyze large-scale experimental telemetry datasets using Python, Pandas, and SQL.",
            "Collaborate with safety researchers to benchmark model behaviors."
        ],
        "qualifications": [
            "Master's or Bachelor's degree in Data Science, Computer Science, Statistics, or AI.",
            "3+ years building and deploying production ML models in Python."
        ],
        "application_url": "https://jobs.lever.co/anthropic/careers-data-science",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 6. PRODUCT MANAGEMENT
    {
        "external_id": "seed-job-006",
        "title": "Lead Technical Product Manager",
        "company": "Uber",
        "location": "San Francisco, CA / Remote",
        "salary": "$175,000 - $220,000",
        "experience": "4-8 years",
        "employment_type": "Full-Time",
        "industry": "Mobility & Marketplaces",
        "description": "Drive product roadmap and strategy for Uber's platform infrastructure. You will author PRDs, define KPIs, coordinate agile sprints across distributed engineering teams, and analyze user conversion funnels.",
        "required_skills": ["Product Management", "Roadmapping", "Agile", "Scrum", "User Stories", "PRDs", "Data Analytics", "SQL"],
        "preferred_skills": ["A/B Testing", "KPIs", "User Research", "JIRA", "Tableau", "Stakeholder Management"],
        "responsibilities": [
            "Own end-to-end product lifecycle from discovery, specification, to delivery.",
            "Translate business objectives into clear technical requirements and user stories.",
            "Analyze metrics and telemetry to optimize conversion and feature adoption."
        ],
        "qualifications": [
            "4+ years of technical product management experience in fast-scaling tech products."
        ],
        "application_url": "https://careers.uber.com/jobs/lead-product-manager",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 7. UI/UX & PRODUCT DESIGN
    {
        "external_id": "seed-job-007",
        "title": "Senior UI/UX & Product Designer",
        "company": "Apple",
        "location": "Cupertino, CA / Hybrid",
        "salary": "$160,000 - $195,000",
        "experience": "4-7 years",
        "employment_type": "Full-Time",
        "industry": "Consumer Tech & Design",
        "description": "Create intuitive, elegant user interfaces and interaction flows for global consumer applications. You will create high-fidelity prototypes in Figma, maintain design systems, and run usability tests.",
        "required_skills": ["UI/UX Design", "Figma", "Design Systems", "Prototyping", "Wireframing", "User Research"],
        "preferred_skills": ["User Testing", "HTML", "CSS", "Storybook", "Adobe XD", "Mobile UI"],
        "responsibilities": [
            "Craft pixel-perfect visual interfaces and interaction patterns.",
            "Evolve our multi-platform Design System across web and mobile platforms.",
            "Conduct qualitative user research and translate feedback into actionable designs."
        ],
        "qualifications": [
            "4+ years of UI/UX design experience with a world-class portfolio."
        ],
        "application_url": "https://jobs.apple.com/en-us/details/senior-product-designer",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 8. MOBILE (IOS / ANDROID / FLUTTER)
    {
        "external_id": "seed-job-008",
        "title": "Senior Mobile Software Engineer (iOS & Flutter)",
        "company": "Spotify",
        "location": "New York, NY / Remote",
        "salary": "$155,000 - $190,000",
        "experience": "3-6 years",
        "employment_type": "Full-Time",
        "industry": "Audio & Media Streaming",
        "description": "Build high-performance audio playback experiences, social sharing features, and responsive interfaces on iOS and cross-platform Flutter applications.",
        "required_skills": ["Swift", "SwiftUI", "iOS", "Flutter", "Dart", "Git", "REST APIs"],
        "preferred_skills": ["Android", "Kotlin", "React Native", "CI/CD", "WebSockets"],
        "responsibilities": [
            "Develop native iOS applications in Swift/SwiftUI and cross-platform modules in Flutter.",
            "Optimize memory usage, audio streaming buffers, and battery efficiency."
        ],
        "qualifications": [
            "3+ years experience building and releasing consumer mobile apps on the App Store."
        ],
        "application_url": "https://www.lifeatspotify.com/jobs/senior-mobile-engineer",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 9. CYBERSECURITY & INFOSEC
    {
        "external_id": "seed-job-009",
        "title": "Lead Cybersecurity & Incident Response Engineer",
        "company": "CrowdStrike",
        "location": "Austin, TX / Remote",
        "salary": "$165,000 - $205,000",
        "experience": "4-7 years",
        "employment_type": "Full-Time",
        "industry": "Cybersecurity",
        "description": "Safeguard cloud infrastructure, execute threat hunting, build automated SIEM detection rules, and perform vulnerability assessments across microservices.",
        "required_skills": ["Cybersecurity", "Network Security", "Linux", "Python", "SOC", "SIEM", "Git"],
        "preferred_skills": ["Penetration Testing", "Wireshark", "Cryptography", "OAuth2", "Docker", "AWS"],
        "responsibilities": [
            "Build automated intrusion detection and incident response playbooks.",
            "Conduct penetration testing, code auditing, and vulnerability scanning."
        ],
        "qualifications": [
            "4+ years of professional cybersecurity or SOC engineering experience."
        ],
        "application_url": "https://crowdstrike.wd5.myworkdayjobs.com/crowdstrikecareers/job/lead-cybersecurity-engineer",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 10. CLOUD DEVOPS & SRE
    {
        "external_id": "seed-job-010",
        "title": "Cloud DevOps & Platform Engineer",
        "company": "Cloudflare",
        "location": "Austin, TX / Remote",
        "salary": "$145,000 - $175,000",
        "experience": "3-6 years",
        "employment_type": "Full-Time",
        "industry": "Cloud & Edge Computing",
        "description": "Architect robust cloud infrastructure, automate deployment pipelines with CI/CD, manage Kubernetes clusters, and guarantee high availability across microservices.",
        "required_skills": ["Docker", "Kubernetes", "AWS", "CI/CD", "Linux", "Terraform", "Git"],
        "preferred_skills": ["Python", "Prometheus", "MongoDB", "GCP", "Bash", "Ansible"],
        "responsibilities": [
            "Provision and maintain cloud infrastructure on AWS and GCP using Terraform.",
            "Manage containerized deployments using Docker and Kubernetes."
        ],
        "qualifications": [
            "3+ years in DevOps, SRE, or Cloud Infrastructure roles."
        ],
        "application_url": "https://www.cloudflare.com/careers/jobs/devops-platform-engineer",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 11. AGENTIC AI & RAG
    {
        "external_id": "seed-job-011",
        "title": "Agentic AI & RAG Platform Engineer",
        "company": "OpenAI",
        "location": "San Francisco, CA / Remote",
        "salary": "$180,000 - $230,000",
        "experience": "2-5 years",
        "employment_type": "Full-Time",
        "industry": "Artificial Intelligence",
        "description": "Build LangGraph-based workflow orchestrators, manage MongoDB Atlas Vector Search embeddings, optimize context windows, and enforce strict prompt safety.",
        "required_skills": ["Python", "LangChain", "LangGraph", "RAG", "Vector Search", "MongoDB", "REST APIs"],
        "preferred_skills": ["FastAPI", "PyTorch", "Docker", "GCP", "OpenAI API", "Redis"],
        "responsibilities": [
            "Design stateful multi-agent workflows using LangGraph and Python.",
            "Implement semantic retrieval pipelines with chunking and hybrid search."
        ],
        "qualifications": [
            "Demonstrated experience building production RAG systems or agent workflows."
        ],
        "application_url": "https://boards.greenhouse.io/openai/jobs/agentic-rag-engineer",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    },

    # 12. FRONTEND (REACT + TYPESCRIPT)
    {
        "external_id": "seed-job-012",
        "title": "Senior Frontend Engineer (React + TypeScript)",
        "company": "Figma",
        "location": "San Francisco, CA / Remote",
        "salary": "$150,000 - $185,000",
        "experience": "3-5 years",
        "employment_type": "Full-Time",
        "industry": "Collaborative Design Technology",
        "description": "Create delightful, high-performance web experiences. You will lead UI engineering for our customer-facing web applications using React, TypeScript, and modern styling libraries.",
        "required_skills": ["React", "TypeScript", "JavaScript", "Tailwind CSS", "HTML", "CSS", "Git"],
        "preferred_skills": ["Next.js", "Redux", "GraphQL", "WebSockets", "Jest", "Figma"],
        "responsibilities": [
            "Build reusable, modular UI component libraries in React and TypeScript.",
            "Collaborate with UX designers to translate wireframes into polished interfaces."
        ],
        "qualifications": [
            "3+ years of professional React and TypeScript development experience."
        ],
        "application_url": "https://boards.greenhouse.io/figma/jobs/frontend-software-engineer",
        "posted_date": datetime.now(timezone.utc).isoformat(),
    }
]

class SeedMarketConnector(BaseJobConnector):
    """Seed connector providing realistic multi-domain market job postings for testing and demonstration."""

    @property
    def source_name(self) -> str:
        return "market_seed"

    def search_jobs(self, query: str, location: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        results = []
        query_lower = query.lower() if query else ""
        loc_lower = location.lower() if location else ""

        for job in SAMPLE_JOBS_MARKET:
            title_match = not query_lower or query_lower in job["title"].lower() or any(query_lower in s.lower() for s in job["required_skills"])
            loc_match = not loc_lower or loc_lower in job["location"].lower() or "remote" in job["location"].lower()
            if title_match and loc_match:
                results.append(self.normalize_job(job))
        return results[:limit]

    def fetch_job(self, external_id: str) -> Optional[Dict[str, Any]]:
        for job in SAMPLE_JOBS_MARKET:
            if job["external_id"] == external_id:
                return self.normalize_job(job)
        return None

    def normalize_job(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        data = dict(raw_data)
        data["source"] = self.source_name
        data["technologies"] = list(set(data.get("required_skills", []) + data.get("preferred_skills", [])))
        return data
