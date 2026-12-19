
from io import BytesIO
import re

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse
from pdfminer.high_level import extract_text

from Courses import ds_course, web_course, android_course

app = FastAPI(title="AI Resume Analyzer")

MAX_FILE_SIZE = 4 * 1024 * 1024

SKILLS = [
    "Python", "Java", "C++", "C", "HTML", "CSS",
    "JavaScript", "React", "Node JS", "SQL", "MySQL",
    "MongoDB", "Machine Learning", "Deep Learning",
    "TensorFlow", "PyTorch", "Cybersecurity",
    "Ethical Hacking", "Kali Linux", "Wireshark", "Nmap",
    "Networking", "DNS", "TCP/IP", "Windows", "Linux",
    "Technical Support", "IT Support", "NOC", "AWS",
    "Docker", "Kubernetes", "Android", "Flutter",
    "Firebase", "Git", "GitHub", "Power BI", "Tableau"
]

ROLE_SKILLS = {
    "Data Scientist": ["Python", "Machine Learning", "TensorFlow"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "React"],
    "Cybersecurity Analyst": ["Cybersecurity", "Kali Linux", "Wireshark"],
    "Android Developer": ["Android", "Flutter", "Firebase"],
    "Cloud Engineer": ["AWS", "Docker", "Kubernetes"],
    "IT Support Engineer": ["Windows", "Networking", "Technical Support"],
    "NOC Engineer": ["Networking", "DNS", "TCP/IP"],
    "Software Developer": ["Python", "Java", "SQL"],
    "AI Engineer": ["Python", "Machine Learning", "Deep Learning"]
}

COURSES = {
    "Data Scientist": ds_course,
    "Web Developer": web_course,
    "Android Developer": android_course
}


HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Resume Analyzer | Aniketh .R</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    padding: 30px 16px;
    background: #0f172a;
    color: #f8fafc;
    font-family: Arial, sans-serif;
}

.container {
    max-width: 950px;
    margin: auto;
}

h1 {
    color: #4ade80;
    text-align: center;
    margin-bottom: 8px;
}

.subtitle {
    text-align: center;
    color: #cbd5e1;
    margin-bottom: 30px;
}

.panel {
    background: #1e293b;
    padding: 25px;
    margin-top: 22px;
    border-radius: 14px;
    border: 1px solid #334155;
}

label {
    display: block;
    margin-top: 16px;
    margin-bottom: 7px;
    font-weight: bold;
}

input, select {
    width: 100%;
    padding: 13px;
    border-radius: 8px;
    border: 1px solid #475569;
    background: #0f172a;
    color: white;
}

button {
    padding: 13px 18px;
    border: none;
    border-radius: 8px;
    background: #22c55e;
    color: #052e16;
    font-weight: bold;
    font-size: 15px;
    cursor: pointer;
}

button:hover {
    background: #4ade80;
}

button:disabled {
    opacity: 0.6;
    cursor: wait;
}

.analyze-btn {
    width: 100%;
    margin-top: 24px;
}

.section-title {
    color: #4ade80;
    border-bottom: 1px solid #475569;
    padding-bottom: 10px;
    margin-bottom: 18px;
}

.details-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 15px;
}

.detail-box {
    background: #0f172a;
    padding: 15px;
    border-radius: 9px;
    overflow-wrap: anywhere;
}

.detail-label {
    display: block;
    color: #94a3b8;
    font-size: 13px;
    margin-bottom: 7px;
}

.detail-value {
    font-weight: bold;
    color: #f8fafc;
}

.score-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 18px;
}

.score-card {
    background: #0f172a;
    padding: 22px;
    border-radius: 12px;
    text-align: center;
}

.score-number {
    font-size: 38px;
    font-weight: bold;
    color: #4ade80;
    margin: 10px 0;
}

.score-label {
    color: #cbd5e1;
    font-size: 14px;
}

.skill-list {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.skill {
    padding: 8px 13px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: bold;
}

.matched {
    background: #14532d;
    color: #bbf7d0;
}

.missing {
    background: #7f1d1d;
    color: #fecaca;
}

.detected {
    background: #1e3a8a;
    color: #bfdbfe;
}

.course-item {
    background: #0f172a;
    padding: 15px;
    border-radius: 9px;
    margin-bottom: 10px;
    overflow-wrap: anywhere;
}

.course-item a {
    color: #4ade80;
    text-decoration: none;
    font-weight: bold;
}

.course-item a:hover {
    text-decoration: underline;
}

.notice {
    color: #cbd5e1;
    line-height: 1.6;
}

.actions {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
}

.actions button {
    flex: 1;
}

.secondary-btn {
    background: #334155;
    color: white;
}

.secondary-btn:hover {
    background: #475569;
}

.footer {
    text-align: center;
    color: #94a3b8;
    margin-top: 30px;
    font-size: 13px;
}

.error {
    color: #fecaca;
    background: #7f1d1d;
    padding: 14px;
    border-radius: 8px;
    margin-top: 15px;
}

[hidden] {
    display: none !important;
}

@media (max-width: 600px) {
    .score-grid {
        grid-template-columns: 1fr;
    }

    .panel {
        padding: 18px;
    }
}

@media print {
    body {
        background: white;
        color: #111827;
        padding: 0;
    }

    .container {
        max-width: 100%;
    }

    .panel, .detail-box, .score-card, .course-item {
        background: white !important;
        color: #111827 !important;
        border: 1px solid #d1d5db;
        break-inside: avoid;
    }

    .section-title, h1 {
        color: #166534 !important;
    }

    .detail-value, .score-label, .notice {
        color: #111827 !important;
    }

    .score-number {
        color: #166534 !important;
    }

    .detail-label, .footer {
        color: #475569 !important;
    }

    .skill {
        border: 1px solid #94a3b8;
    }

    .matched {
        color: #166534 !important;
        background: #dcfce7 !important;
    }

    .missing {
        color: #991b1b !important;
        background: #fee2e2 !important;
    }

    .detected {
        color: #1e40af !important;
        background: #dbeafe !important;
    }

    .course-item a {
        color: #166534 !important;
    }

    .no-print, #uploadPanel, .footer {
        display: none !important;
    }

    #resultPanel {
        display: block !important;
    }

    .panel {
        margin-top: 12px;
        padding: 15px;
    }
}
</style>
</head>

<body>
<div class="container">

    <h1>AI Resume Analyzer</h1>
    <p class="subtitle">
        ATS Resume Screening & Career Recommendation System
    </p>

    <div class="panel no-print" id="uploadPanel">
        <h2 class="section-title">Upload Your Resume</h2>

        <form id="resumeForm">

            <label>Your Name</label>
            <input name="name" required placeholder="Enter your name">

            <label>Email Address</label>
            <input name="email" type="email" placeholder="Enter your email">

            <label>Target Job Role</label>
            <select name="target_role" required>
                <option>Data Scientist</option>
                <option>Web Developer</option>
                <option>Cybersecurity Analyst</option>
                <option>Android Developer</option>
                <option>Cloud Engineer</option>
                <option>IT Support Engineer</option>
                <option>NOC Engineer</option>
                <option>Software Developer</option>
                <option>AI Engineer</option>
            </select>

            <label>Mobile Number</label>
            <input name="mobile" placeholder="Enter mobile number">

            <label>Upload Resume (PDF, maximum 4 MB)</label>
            <input
                name="resume"
                type="file"
                accept=".pdf,application/pdf"
                required
            >

            <button class="analyze-btn" type="submit" id="submitBtn">
                Analyze Resume
            </button>

        </form>

        <div id="errorBox" class="error" hidden></div>
    </div>

    <div id="resultPanel" hidden>

        <div class="panel">
            <h2 class="section-title">Resume Analysis Report</h2>
            <p class="notice">Analysis completed successfully.</p>

            <div class="details-grid">
                <div class="detail-box">
                    <span class="detail-label">Candidate Name</span>
                    <span class="detail-value" id="candidateName"></span>
                </div>

                <div class="detail-box">
                    <span class="detail-label">Email Address</span>
                    <span class="detail-value" id="candidateEmail"></span>
                </div>

                <div class="detail-box">
                    <span class="detail-label">Mobile Number</span>
                    <span class="detail-value" id="candidateMobile"></span>
                </div>

                <div class="detail-box">
                    <span class="detail-label">Target Job Role</span>
                    <span class="detail-value" id="candidateRole"></span>
                </div>
            </div>
        </div>

        <div class="panel">
            <h2 class="section-title">Performance Scores</h2>

            <div class="score-grid">
                <div class="score-card">
                    <div class="score-label">ATS Match Score</div>
                    <div class="score-number" id="atsScore">0%</div>
                    <div class="score-label">Required skills matched</div>
                </div>

                <div class="score-card">
                    <div class="score-label">Resume Score</div>
                    <div class="score-number" id="resumeScore">0%</div>
                    <div class="score-label">Resume content score</div>
                </div>
            </div>
        </div>

        <div class="panel">
            <h2 class="section-title">Matched Skills</h2>
            <div class="skill-list" id="matchedSkills"></div>
        </div>

        <div class="panel">
            <h2 class="section-title">Missing Required Skills</h2>
            <div class="skill-list" id="missingSkills"></div>
        </div>

        <div class="panel">
            <h2 class="section-title">All Detected Skills</h2>
            <div class="skill-list" id="detectedSkills"></div>
        </div>

        <div class="panel">
            <h2 class="section-title">Recommended Courses</h2>
            <div id="courses"></div>
        </div>

        <div class="panel">
            <h2 class="section-title">Analysis Information</h2>
            <p class="notice" id="analysisNote"></p>
        </div>

        <div class="panel no-print">
            <div class="actions">
                <button onclick="window.print()">
                    Print / Save Report as PDF
                </button>

                <button class="secondary-btn" onclick="resetReport()">
                    Analyze Another Resume
                </button>
            </div>
        </div>

    </div>

    <p class="footer">Developed by Aniketh .R</p>

</div>

<script>
const form = document.getElementById("resumeForm");
const submitBtn = document.getElementById("submitBtn");
const resultPanel = document.getElementById("resultPanel");
const errorBox = document.getElementById("errorBox");

function setText(id, value) {
    document.getElementById(id).textContent = value || "Not provided";
}

function showSkills(containerId, skills, className) {
    const container = document.getElementById(containerId);
    container.replaceChildren();

    if (!skills || skills.length === 0) {
        const message = document.createElement("p");
        message.className = "notice";
        message.textContent = "No skills in this category.";
        container.appendChild(message);
        return;
    }

    skills.forEach(skill => {
        const badge = document.createElement("span");
        badge.className = "skill " + className;
        badge.textContent = skill;
        container.appendChild(badge);
    });
}

function showCourses(courses) {
    const container = document.getElementById("courses");
    container.replaceChildren();

    if (!courses || courses.length === 0) {
        const message = document.createElement("p");
        message.className = "notice";
        message.textContent =
            "No course recommendations are currently available for this role.";
        container.appendChild(message);
        return;
    }

    courses.forEach(course => {
        const item = document.createElement("div");
        item.className = "course-item";

        if (course.link && course.link.startsWith("https://")) {
            const link = document.createElement("a");
            link.textContent = course.name;
            link.href = course.link;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            item.appendChild(link);
        } else {
            item.textContent = course.name;
        }

        container.appendChild(item);
    });
}

function displayReport(data) {
    setText("candidateName", data.candidate.name);
    setText("candidateEmail", data.candidate.email);
    setText("candidateMobile", data.candidate.mobile);
    setText("candidateRole", data.candidate.target_role);

    setText("atsScore", data.ats_score + "%");
    setText("resumeScore", data.resume_score + "%");

    showSkills("matchedSkills", data.matched_skills, "matched");
    showSkills("missingSkills", data.missing_skills, "missing");
    showSkills("detectedSkills", data.detected_skills, "detected");

    showCourses(data.course_recommendations);
    setText("analysisNote", data.note);

    resultPanel.hidden = false;
    errorBox.hidden = true;

    resultPanel.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}

function resetReport() {
    form.reset();
    resultPanel.hidden = true;
    errorBox.hidden = true;
    submitBtn.disabled = false;
    submitBtn.textContent = "Analyze Resume";

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

form.addEventListener("submit", async function(event) {
    event.preventDefault();

    errorBox.hidden = true;
    resultPanel.hidden = true;
    submitBtn.disabled = true;
    submitBtn.textContent = "Analyzing...";

    try {
        const response = await fetch("/api/analyze", {
            method: "POST",
            body: new FormData(form)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Resume analysis failed.");
        }

        displayReport(data);

    } catch (error) {
        errorBox.textContent = error.message;
        errorBox.hidden = false;
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Analyze Resume";
    }
});
</script>

</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    return HTML


@app.post("/api/analyze")
async def analyze_resume(
    name: str = Form(...),
    email: str = Form(""),
    target_role: str = Form(...),
    mobile: str = Form(""),
    resume: UploadFile = File(...)
):
    if target_role not in ROLE_SKILLS:
        raise HTTPException(
            status_code=400,
            detail="Invalid job role."
        )

    if not resume.filename or not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    file_bytes = await resume.read()

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="PDF must be 4 MB or smaller."
        )

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    try:
        resume_text = extract_text(BytesIO(file_bytes))
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not read this PDF."
        )

    if not resume_text or not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found. Please upload a text-based PDF."
        )

    text_lower = resume_text.lower()

    detected_skills = []

    for skill in SKILLS:
        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(skill.lower())
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, text_lower):
            detected_skills.append(skill)

    required_skills = ROLE_SKILLS[target_role]

    detected_lower = [skill.lower() for skill in detected_skills]

    matched_skills = [
        skill for skill in required_skills
        if skill.lower() in detected_lower
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in matched_skills
    ]

    if required_skills:
        ats_score = round(
            len(matched_skills) / len(required_skills) * 100
        )
    else:
        ats_score = 0

    resume_score = 40 + (3 * len(detected_skills))

    if "project" in text_lower:
        resume_score += 15

    if "internship" in text_lower:
        resume_score += 10

    if "github" in text_lower:
        resume_score += 5

    if "linkedin" in text_lower:
        resume_score += 5

    resume_score = min(resume_score, 100)

    course_recommendations = []

    for course in COURSES.get(target_role, []):
        if isinstance(course, (list, tuple)) and len(course) >= 2:
            course_recommendations.append({
                "name": str(course[0]),
                "link": str(course[1])
            })

    return {
        "candidate": {
            "name": name,
            "email": email,
            "mobile": mobile,
            "target_role": target_role
        },
        "ats_score": ats_score,
        "resume_score": resume_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "detected_skills": detected_skills,
        "course_recommendations": course_recommendations,
        "note": (
            "This report uses keyword matching and predefined scoring rules. "
            "It is an automated screening estimate, not a guarantee of ATS "
            "acceptance or a decision by a trained AI model."
        )
    }

