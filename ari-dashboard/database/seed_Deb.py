import os
import sys
from sqlalchemy.orm import Session
from sqlalchemy import select
from database.db import SessionLocal, engine
from database.models import Base, JobPosition, Question, User
import json

Base.metadata.create_all(bind=engine)

job_positions_data = [
    'Software Developer / Engineer',
    'Data Scientist / Analyst',
    'AI / ML Engineer',
    'Cybersecurity Specialist',
    'Digital Marketing Specialist',
    'Project Manager',
    'UX/UI Designer',
    'DevOps Engineer',
    'Customer Support Representative',
    'Financial Analyst'
]

questions_by_title = {
    "Software Developer / Engineer": [
        ("What programming languages do you master and in which projects have you used them?", "2–3 modern languages + clear example projects"),
        ("How do you manage version control with Git in distributed teams?", "Uses branching strategy + pull requests + reviews"),
        ("Describe a complex technical issue you solved.", "Describes issue, approach, and resolution effectively"),
        ("How do you ensure your code is clean and maintainable?", "Uses modular code, naming conventions, comments, tests"),
        ("What agile methodologies have you worked with, and how did you contribute?", "Familiar with Scrum/Kanban + participates in key ceremonies"),
        ("How do you test and deploy new features in collaborative environments?", "Uses unit tests + CI/CD pipelines + peer review")
    ],
    "Data Scientist / Analyst": [
        ("How do you decide which model to apply based on the problem type?", "Matches model to task (e.g., regression, classification)"),
        ("How do you handle missing or outlier data?", "Uses imputation or removal with justification"),
        ("What tools do you use for data visualization and why?", "Mentions 1–2 tools + use case (e.g., Tableau, matplotlib)"),
        ("Describe a project where you delivered business-critical insights.", "Explains goal, insight, and impact"),
        ("How do you evaluate the accuracy and validity of your models?", "Uses cross-validation + relevant metrics"),
        ("How do you communicate technical results to a non-technical audience?", "Simplifies terms + uses visuals and business context")
    ],
    "AI / ML Engineer": [
        ("Which ML frameworks do you prefer and why?", "Names key frameworks (e.g., PyTorch, TensorFlow) + reason"),
        ("How do you prevent model overfitting?", "Mentions dropout, regularization, data augmentation"),
        ("Describe a project where you deployed a model into production.", "Outlines deployment process + monitoring"),
        ("How do you select and clean your data before training?", "Mentions feature selection + handling missing data"),
        ("What metrics do you use to evaluate classification and regression models?", "Lists classification and regression metrics"),
        ("Have you worked with deep learning? Describe an architecture you implemented.", "Names architecture + layers or key details")
    ],
    "Cybersecurity Specialist": [
        ("How do you identify and mitigate vulnerabilities in cloud systems?", "Mentions scanning tools + patching + IAM practices"),
        ("Describe a security incident you handled.", "Describes threat, response, and resolution"),
        ("What tools do you use for security analysis (e.g., Wireshark, Nmap)?", "Lists tools + specific purpose"),
        ("What steps do you follow to perform a security audit?", "Lists stages: assess, scan, report, follow-up"),
        ("How do you secure distributed networks and systems?", "Uses firewalls, VPN, encryption, zero-trust"),
        ("How do you stay up to date with current security threats and trends?", "Uses CVE databases, forums, training, news")
    ],
    "Digital Marketing Specialist": [
        ("How do you define and measure the ROI of a digital campaign?", "Mentions KPIs + tracking tools + ROI formula"),
        ("What platforms do you use for SEO and SEM?", "Lists Google Ads, SEMrush, etc., + purpose"),
        ("Describe a campaign you successfully designed and executed.", "Mentions goal, tools, execution, results"),
        ("How do you segment audiences for personalized campaigns?", "Based on behavior, location, interests"),
        ("What marketing automation tools do you use (e.g., HubSpot)?", "Lists tools + how used"),
        ("How do you adapt strategy to changes in algorithms or policies?", "Mentions monitoring trends, testing, continuous updates")
    ],
    "Project Manager": [
        ("How do you prioritize tasks and manage deadlines with your team?", "Uses backlog, roadmap, and tools like Jira or Asana"),
        ("How do you handle project scope changes?", "Uses change requests, evaluates impact, and updates stakeholders"),
        ("Describe a project you delivered on time and within budget.", "States project, team, tools, and result"),
        ("How do you manage cross-functional teams remotely?", "Uses communication tools + regular check-ins + role clarity"),
        ("How do you measure project success?", "Uses KPIs, timelines, budget adherence, stakeholder feedback"),
        ("What project management methodologies are you experienced with?", "Mentions Scrum, Agile, Waterfall + practical examples")
    ],
    "UX/UI Designer": [
        ("What design tools do you use and why?", "Names tools (e.g., Figma, Sketch) + design rationale"),
        ("How do you ensure your designs are user-centered?", "Mentions user research, personas, testing"),
        ("Describe your design process from concept to prototype.", "Lists stages: research, wireframe, prototype, test"),
        ("How do you handle feedback and iterations?", "Gathers, prioritizes, and implements based on insights"),
        ("How do you ensure accessibility in your designs?", "Uses contrast checks, keyboard nav, semantic HTML"),
        ("How do you collaborate with developers?", "Clear specs, design systems, and shared tools")
    ],
    "DevOps Engineer": [
        ("What tools do you use for CI/CD pipelines and why?", "Mentions Jenkins, GitLab CI, etc. + use case"),
        ("How do you ensure high availability and scalability in deployments?", "Uses autoscaling, container orchestration, monitoring"),
        ("Describe how you manage infrastructure as code.", "Uses Terraform, Ansible + version control"),
        ("How do you monitor application performance and respond to issues?", "Uses Prometheus, Grafana, logs, alerts"),
        ("How do you ensure secure deployments?", "Uses secrets management, scanning, access controls"),
        ("What cloud providers have you worked with and in what context?", "Lists providers (AWS, Azure, GCP) + example deployments")
    ],
    "Customer Support Representative": [
        ("How do you handle an angry or dissatisfied customer?", "Listens, empathizes, solves issue calmly"),
        ("What tools have you used for customer communication and tracking?", "Names CRM/ticket systems (Zendesk, Salesforce)"),
        ("Describe a time you exceeded customer expectations.", "Shares a clear example with positive impact"),
        ("How do you prioritize multiple customer issues?", "Uses urgency/impact matrix + clear system"),
        ("How do you document and follow up on customer issues?", "Accurately logs details + uses follow-up protocol"),
        ("How do you stay updated on products/services?", "Reads updates, attends training, uses internal documentation")
    ],
    "Financial Analyst": [
        ("How do you perform financial forecasting?", "Uses historical data + modeling tools (Excel, Power BI)"),
        ("What financial metrics do you use to assess company performance?", "Mentions ROI, EBITDA, cash flow, etc."),
        ("How do you validate the accuracy of financial reports?", "Cross-checks data, reviews assumptions, audits"),
        ("Describe a time you found a financial risk and proposed a solution.", "Gives brief case, risk, solution"),
        ("What tools and software are you experienced with?", "Lists Excel, Tableau, SAP, etc."),
        ("How do you present financial insights to non-financial stakeholders?", "Uses visuals, simple language, actionable takeaways")
    ]
}


def seed_database():
    session: Session = SessionLocal()
    try:
        print("Insertando usuario anónimo...")
        anonymous_user = session.scalar(select(User).where(User.email == "anonymous@example.com"))
        if not anonymous_user:
            anonymous_user = User(
                full_name="Anonymous",
                email="anonymous@example.com"
            )
            session.add(anonymous_user)
            session.commit()

        print("Insertando puestos...")
        for title in job_positions_data:
            exists = session.scalar(select(JobPosition).where(JobPosition.title == title))
            if not exists:
                session.add(JobPosition(
                    title=title,
                    description=f"Description for {title}"
                ))
        session.commit()

        print("Insertando preguntas...")
        for title, questions in questions_by_title.items():
            job = session.scalar(select(JobPosition).where(JobPosition.title == title))
            if job:
                for q in questions:
                    if len(q) == 2:
                        text, expected = q
                        weight = None
                    else:
                        text, expected, weight = q

                    exists_q = session.scalar(
                        select(Question).where(Question.text == text, Question.job_position_id == job.id)
                    )
                    if not exists_q:
                        session.add(Question(
                            text=text,
                            expected_response=expected,
                            relevance_weight=weight,
                            job_position_id=job.id
                        ))

        session.commit()
        print("Base de datos poblada exitosamente.")
    except Exception as e:
        print(f"Error al poblar la base de datos: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    seed_database()
