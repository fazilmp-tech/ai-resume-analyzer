# ─── JOB DATASET ──────────────────────────────────────────────
# Each entry is a rich keyword profile for a job role.
# Used by TF-IDF vectorizer for cosine similarity matching.

JOBS = [
    # Tech / Data
    "python machine learning deep learning data science pandas numpy scikit-learn tensorflow pytorch statistics sql data analysis model training",
    "web development html css javascript react typescript nodejs nextjs tailwind responsive design frontend ui ux",
    "backend development python fastapi django rest api sql postgresql docker microservices devops git",
    "deep learning computer vision nlp transformers hugging face pytorch tensorflow ai research llm large language models",
    "data engineering sql etl pipeline airflow spark hadoop data warehouse bigquery cloud aws gcp",
    "devops engineer docker kubernetes aws azure ci cd jenkins terraform linux shell scripting git cloud",
    "full stack developer react nodejs python sql docker git rest api frontend backend javascript typescript",
    "mobile developer android ios swift kotlin react native flutter app development ui ux firebase",
    "cybersecurity network security penetration testing ethical hacking linux python firewalls siem soc",
    "cloud architect aws azure gcp terraform kubernetes microservices serverless devops infrastructure",

    # Business / Management
    "business management leadership communication strategy operations project management stakeholder agile scrum",
    "marketing digital marketing seo sem social media branding advertising content strategy analytics",
    "sales communication negotiation crm customer relationship pipeline revenue b2b lead generation",
    "product management roadmap agile scrum user stories stakeholder communication metrics okr prioritization",
    "human resources recruitment talent acquisition onboarding employee relations payroll hris performance",

    # Finance
    "financial analyst finance accounting excel financial modelling valuation forecasting reporting dcf",
    "banking investment finance credit risk portfolio management regulatory compliance trading",
    "accounting taxation bookkeeping gst tally excel audit financial statements balance sheet",

    # Healthcare
    "nursing patient care clinical healthcare hospital icu vitals medication ward emergency",
    "pharmacy drugs medication dispensing clinical pharmacology patient counselling healthcare",
    "doctor clinical diagnosis treatment medicine surgery patient care hospital",

    # Education
    "teaching education curriculum lesson planning classroom management assessment training learning",
    "academic research publishing methodology data analysis literature review grant writing university",

    # Design
    "graphic design photoshop illustrator branding visual identity typography print digital",
    "ui ux design figma user research wireframing prototyping design systems accessibility",

    # Engineering
    "mechanical engineering cad solidworks autocad product design manufacturing simulation fea",
    "civil engineering construction site management structural design autocad project supervision",
    "electrical engineering circuits pcb embedded systems plc automation power systems",
]

TITLES = [
    "Data Scientist",
    "Frontend Developer",
    "Backend Developer",
    "AI / ML Engineer",
    "Data Engineer",
    "DevOps Engineer",
    "Full Stack Developer",
    "Mobile Developer",
    "Cybersecurity Analyst",
    "Cloud Architect",
    "Business Manager",
    "Marketing Specialist",
    "Sales Executive",
    "Product Manager",
    "HR Manager",
    "Financial Analyst",
    "Banking Officer",
    "Accountant",
    "Nurse",
    "Pharmacist",
    "Doctor",
    "Teacher",
    "Research Analyst",
    "Graphic Designer",
    "UI/UX Designer",
    "Mechanical Engineer",
    "Civil Engineer",
    "Electrical Engineer",
]

assert len(JOBS) == len(TITLES), "JOBS and TITLES must have the same length!"