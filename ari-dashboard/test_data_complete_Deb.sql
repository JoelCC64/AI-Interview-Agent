-- Insert test data for the new database structure
-- This script assumes job_positions and some questions are already created by seed.py

-- Insert users (the seed.py only creates anonymous user, so we can add the test users)
INSERT INTO users (full_name, email, created_at, updated_at)
VALUES
    ('Maria Johnson', 'maria.johnson@email.com', NOW() - INTERVAL '30 days', NOW() - INTERVAL '30 days'),
    ('Charles Rodriguez', 'charles.rodriguez@email.com', NOW() - INTERVAL '25 days', NOW() - INTERVAL '25 days'),
    ('Anna Martinez', 'anna.martinez@email.com', NOW() - INTERVAL '20 days', NOW() - INTERVAL '20 days'),
    ('Louis Fernandez', 'louis.fernandez@email.com', NOW() - INTERVAL '15 days', NOW() - INTERVAL '15 days'),
    ('Patricia Silva', 'patricia.silva@email.com', NOW() - INTERVAL '10 days', NOW() - INTERVAL '10 days'),
    ('Robert Morales', 'robert.morales@email.com', NOW() - INTERVAL '8 days', NOW() - INTERVAL '8 days'),
    ('Carmen Lopez', 'carmen.lopez@email.com', NOW() - INTERVAL '5 days', NOW() - INTERVAL '5 days'),
    ('Diego Herrera', 'diego.herrera@email.com', NOW() - INTERVAL '3 days', NOW() - INTERVAL '3 days')
ON CONFLICT (email) DO NOTHING;

-- Insert test interviews (using existing user IDs)
-- We need to get the actual user IDs after they're inserted
INSERT INTO interviews (id, user_id, score_total, final_feedback, status, created_at, updated_at)
VALUES
    -- Maria Johnson - Software Developer
    ('660e8400-e29b-41d4-a716-446655440001',
     (SELECT id FROM users WHERE email = 'maria.johnson@email.com'),
     85.50, 'Excellent candidate with solid technical knowledge. Demonstrates practical experience in web development and good communication skills. Recommended for hiring.',
     'completed', NOW() - INTERVAL '29 days', NOW() - INTERVAL '29 days'),

    -- Charles Rodriguez - Software Developer
    ('660e8400-e29b-41d4-a716-446655440002',
     (SELECT id FROM users WHERE email = 'charles.rodriguez@email.com'),
     72.25, 'Candidate with good technical potential but needs improvement in agile methodologies. His problem-solving responses were satisfactory.',
     'completed', NOW() - INTERVAL '24 days', NOW() - INTERVAL '24 days'),

    -- Anna Martinez - Data Scientist
    ('660e8400-e29b-41d4-a716-446655440003',
     (SELECT id FROM users WHERE email = 'anna.martinez@email.com'),
     91.75, 'Exceptional candidate with extensive experience in data science. Demonstrated advanced ML knowledge and excellent analytical capabilities. Highly recommended.',
     'completed', NOW() - INTERVAL '19 days', NOW() - INTERVAL '19 days'),

    -- Louis Fernandez - Software Developer (Junior)
    ('660e8400-e29b-41d4-a716-446655440004',
     (SELECT id FROM users WHERE email = 'louis.fernandez@email.com'),
     68.00, 'Junior candidate with solid basic knowledge. Shows enthusiasm and willingness to learn. Could be a good option for entry-level position.',
     'completed', NOW() - INTERVAL '14 days', NOW() - INTERVAL '14 days'),

    -- Patricia Silva - UX/UI Designer
    ('660e8400-e29b-41d4-a716-446655440005',
     (SELECT id FROM users WHERE email = 'patricia.silva@email.com'),
     88.25, 'Excellent candidate for UX/UI Designer. Impressive portfolio and well-structured user-centered design methodology.',
     'completed', NOW() - INTERVAL '9 days', NOW() - INTERVAL '9 days'),

    -- Robert Morales - DevOps Engineer
    ('660e8400-e29b-41d4-a716-446655440006',
     (SELECT id FROM users WHERE email = 'robert.morales@email.com'),
     79.50, 'Candidate with good DevOps experience. Solid knowledge in CI/CD and cloud computing. Some areas for improvement in monitoring.',
     'completed', NOW() - INTERVAL '7 days', NOW() - INTERVAL '7 days'),

    -- Carmen Lopez - Customer Support
    ('660e8400-e29b-41d4-a716-446655440007',
     (SELECT id FROM users WHERE email = 'carmen.lopez@email.com'),
     82.75, 'Candidate with excellent communication skills and customer service experience. Very professional handling of difficult situations.',
     'completed', NOW() - INTERVAL '4 days', NOW() - INTERVAL '4 days'),

    -- Diego Herrera - Financial Analyst
    ('660e8400-e29b-41d4-a716-446655440008',
     (SELECT id FROM users WHERE email = 'diego.herrera@email.com'),
     76.00, 'Candidate with solid financial knowledge. Experience in risk analysis and forecasting. Needs improvement in results presentation.',
     'completed', NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days');

-- Insert test responses (responses_metadata)
-- Using dynamic queries to find the correct question IDs from the existing data
INSERT INTO responses_metadata (interview_id, question_id, answer_text, created_at, updated_at)
VALUES
    -- Maria Johnson (Software Developer) - Interview 1
    ('660e8400-e29b-41d4-a716-446655440001',
     (SELECT id FROM questions WHERE text LIKE '%programming languages%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Software Developer / Engineer') LIMIT 1),
     'I mainly work with JavaScript, Python, and Java. In my last project I developed a full-stack web application using React on the frontend and Node.js with Express on the backend. I have also worked with Python for APIs using FastAPI and Java for microservices with Spring Boot.',
     NOW() - INTERVAL '29 days', NOW() - INTERVAL '29 days'),

    ('660e8400-e29b-41d4-a716-446655440001',
     (SELECT id FROM questions WHERE text LIKE '%version control%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Software Developer / Engineer') LIMIT 1),
     'I use Git with feature branching strategy. We work with pull requests that require at least one review before merging. We use GitHub Actions for CI/CD and have protection on the main branch.',
     NOW() - INTERVAL '29 days', NOW() - INTERVAL '29 days'),

    -- Charles Rodriguez (Software Developer) - Interview 2
    ('660e8400-e29b-41d4-a716-446655440002',
     (SELECT id FROM questions WHERE text LIKE '%programming languages%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Software Developer / Engineer') LIMIT 1),
     'I mainly work with Python and JavaScript. I have developed REST APIs with Django and frontend applications with Vue.js. I also have basic experience with Go.',
     NOW() - INTERVAL '24 days', NOW() - INTERVAL '24 days'),

    ('660e8400-e29b-41d4-a716-446655440002',
     (SELECT id FROM questions WHERE text LIKE '%agile methodologies%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Software Developer / Engineer') LIMIT 1),
     'I have basically worked with Scrum. I participated in dailies and sprint planning, but I have not had much experience with more advanced ceremonies like structured retrospectives.',
     NOW() - INTERVAL '24 days', NOW() - INTERVAL '24 days'),

    -- Anna Martinez (Data Scientist) - Interview 3
    ('660e8400-e29b-41d4-a716-446655440003',
     (SELECT id FROM questions WHERE text LIKE '%model to apply%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Data Scientist / Analyst') LIMIT 1),
     'First I analyze the type of problem: for classification I use Random Forest or XGBoost, for regression Linear Regression or SVR depending on complexity. For unstructured data I implement neural networks. I always evaluate with cross-validation.',
     NOW() - INTERVAL '19 days', NOW() - INTERVAL '19 days'),

    ('660e8400-e29b-41d4-a716-446655440003',
     (SELECT id FROM questions WHERE text LIKE '%business-critical insights%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Data Scientist / Analyst') LIMIT 1),
     'I developed a churn prediction model that identified customer cancellation patterns. I implemented a dashboard in Tableau that allowed the sales team to reduce churn rate by 15% in 6 months, generating $500K in retained revenue.',
     NOW() - INTERVAL '19 days', NOW() - INTERVAL '19 days'),

    -- Louis Fernandez (Junior Software Developer) - Interview 4
    ('660e8400-e29b-41d4-a716-446655440004',
     (SELECT id FROM questions WHERE text LIKE '%programming languages%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Software Developer / Engineer') LIMIT 1),
     'I know basic JavaScript and some Python. I have done some personal projects with HTML, CSS and vanilla JavaScript. I am learning React on my own.',
     NOW() - INTERVAL '14 days', NOW() - INTERVAL '14 days'),

    ('660e8400-e29b-41d4-a716-446655440004',
     (SELECT id FROM questions WHERE text LIKE '%clean and maintainable%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Software Developer / Engineer') LIMIT 1),
     'I try to use descriptive variable names and comment my code. I have read about SOLID principles but I do not yet apply them consistently in large projects.',
     NOW() - INTERVAL '14 days', NOW() - INTERVAL '14 days'),

    -- Patricia Silva (UX/UI Designer) - Interview 5
    ('660e8400-e29b-41d4-a716-446655440005',
     (SELECT id FROM questions WHERE text LIKE '%design tools%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'UX/UI Designer') LIMIT 1),
     'I mainly use Figma for interface design and prototyping. I also work with Adobe XD for more complex projects and Sketch for collaboration with iOS development teams. Figma allows me to work collaboratively in real time.',
     NOW() - INTERVAL '9 days', NOW() - INTERVAL '9 days'),

    ('660e8400-e29b-41d4-a716-446655440005',
     (SELECT id FROM questions WHERE text LIKE '%user-centered%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'UX/UI Designer') LIMIT 1),
     'I start each project with user research: interviews, surveys and behavior analysis. I create personas based on real data and use journey mapping. I always validate designs with usability testing before development.',
     NOW() - INTERVAL '9 days', NOW() - INTERVAL '9 days'),

    -- Robert Morales (DevOps Engineer) - Interview 6
    ('660e8400-e29b-41d4-a716-446655440006',
     (SELECT id FROM questions WHERE text LIKE '%CI/CD pipelines%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'DevOps Engineer') LIMIT 1),
     'I mainly use Jenkins and GitLab CI. I have configured pipelines that include automated testing, building containers with Docker, and deployment to Kubernetes. I also implement quality gates with SonarQube.',
     NOW() - INTERVAL '7 days', NOW() - INTERVAL '7 days'),

    ('660e8400-e29b-41d4-a716-446655440006',
     (SELECT id FROM questions WHERE text LIKE '%infrastructure as code%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'DevOps Engineer') LIMIT 1),
     'I work with Terraform for infrastructure provisioning on AWS. I use Ansible for configuration management. Everything is versioned in Git and we apply the same code review principles to infrastructure.',
     NOW() - INTERVAL '7 days', NOW() - INTERVAL '7 days'),

    -- Carmen Lopez (Customer Support) - Interview 7
    ('660e8400-e29b-41d4-a716-446655440007',
     (SELECT id FROM questions WHERE text LIKE '%angry or dissatisfied%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Customer Support Representative') LIMIT 1),
     'First I listen actively without interrupting, I show empathy by acknowledging their frustration. Then I identify the specific problem and offer concrete solutions. If I cannot resolve immediately, I explain the next steps and maintain constant communication.',
     NOW() - INTERVAL '4 days', NOW() - INTERVAL '4 days'),

    ('660e8400-e29b-41d4-a716-446655440007',
     (SELECT id FROM questions WHERE text LIKE '%exceeded customer expectations%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Customer Support Representative') LIMIT 1),
     'A customer lost important data due to a technical error. In addition to coordinating with the technical team to recover the information, I provided a manual backup that I had created and offered a free training session. The customer was so satisfied that they referred 3 new clients.',
     NOW() - INTERVAL '4 days', NOW() - INTERVAL '4 days'),

    -- Diego Herrera (Financial Analyst) - Interview 8
    ('660e8400-e29b-41d4-a716-446655440008',
     (SELECT id FROM questions WHERE text LIKE '%financial forecasting%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Financial Analyst') LIMIT 1),
     'I use time series models with historical data from at least 3 years. I apply techniques like ARIMA and trend analysis. I use Excel with Power Query and Python for more complex analysis. I always include sensitivity analysis and scenarios.',
     NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days'),

    ('660e8400-e29b-41d4-a716-446655440008',
     (SELECT id FROM questions WHERE text LIKE '%financial risk%' AND job_position_id = (SELECT id FROM job_positions WHERE title = 'Financial Analyst') LIMIT 1),
     'I identified that our exposure to exchange rate variations was excessive. I proposed a hedging strategy with forwards and supplier diversification. We implemented the solution and reduced foreign exchange risk by 40%.',
     NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days');

-- Insert response evaluations
-- We need to get the response IDs after they're inserted
-- Since we can't predict the exact IDs, we'll use a more complex approach
INSERT INTO response_evaluations (response_id, score, calc_score, llm_feedback, created_at)
SELECT
    rm.id,
    CASE
        -- Maria Johnson evaluations
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440001' AND q.text LIKE '%programming languages%' THEN 90.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440001' AND q.text LIKE '%version control%' THEN 85.00
        -- Charles Rodriguez evaluations
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440002' AND q.text LIKE '%programming languages%' THEN 75.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440002' AND q.text LIKE '%agile methodologies%' THEN 60.00
        -- Anna Martinez evaluations
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440003' AND q.text LIKE '%model to apply%' THEN 95.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440003' AND q.text LIKE '%business-critical insights%' THEN 92.00
        -- Louis Fernandez evaluations
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440004' AND q.text LIKE '%programming languages%' THEN 65.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440004' AND q.text LIKE '%clean and maintainable%' THEN 55.00
        -- Patricia Silva evaluations
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440005' AND q.text LIKE '%design tools%' THEN 88.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440005' AND q.text LIKE '%user-centered%' THEN 90.00
        -- Robert Morales evaluations
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440006' AND q.text LIKE '%CI/CD pipelines%' THEN 82.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440006' AND q.text LIKE '%infrastructure as code%' THEN 78.00
        -- Carmen Lopez evaluations
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440007' AND q.text LIKE '%angry or dissatisfied%' THEN 85.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440007' AND q.text LIKE '%exceeded customer expectations%' THEN 88.00
        -- Diego Herrera evaluations
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440008' AND q.text LIKE '%financial forecasting%' THEN 80.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440008' AND q.text LIKE '%financial risk%' THEN 75.00
        ELSE 70.00
    END as score,
    CASE
        -- Maria Johnson calc_scores
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440001' AND q.text LIKE '%programming languages%' THEN 88.50
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440001' AND q.text LIKE '%version control%' THEN 82.00
        -- Charles Rodriguez calc_scores
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440002' AND q.text LIKE '%programming languages%' THEN 72.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440002' AND q.text LIKE '%agile methodologies%' THEN 65.00
        -- Anna Martinez calc_scores
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440003' AND q.text LIKE '%model to apply%' THEN 92.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440003' AND q.text LIKE '%business-critical insights%' THEN 90.00
        -- Louis Fernandez calc_scores
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440004' AND q.text LIKE '%programming languages%' THEN 60.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440004' AND q.text LIKE '%clean and maintainable%' THEN 58.00
        -- Patricia Silva calc_scores
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440005' AND q.text LIKE '%design tools%' THEN 85.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440005' AND q.text LIKE '%user-centered%' THEN 87.00
        -- Robert Morales calc_scores
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440006' AND q.text LIKE '%CI/CD pipelines%' THEN 80.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440006' AND q.text LIKE '%infrastructure as code%' THEN 75.00
        -- Carmen Lopez calc_scores
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440007' AND q.text LIKE '%angry or dissatisfied%' THEN 82.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440007' AND q.text LIKE '%exceeded customer expectations%' THEN 85.00
        -- Diego Herrera calc_scores
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440008' AND q.text LIKE '%financial forecasting%' THEN 78.00
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440008' AND q.text LIKE '%financial risk%' THEN 72.00
        ELSE 68.00
    END as calc_score,
    CASE
        -- Maria Johnson feedback
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440001' AND q.text LIKE '%programming languages%'
            THEN 'Excellent response. Demonstrates mastery of multiple modern languages with specific project examples. Shows practical experience in relevant full-stack technologies.'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440001' AND q.text LIKE '%version control%'
            THEN 'Good understanding of Git flow and best practices. Mentions key elements like PR reviews and CI/CD. Could deepen in conflict resolution strategies.'
        -- Charles Rodriguez feedback
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440002' AND q.text LIKE '%programming languages%'
            THEN 'Adequate but limited technical knowledge. Basic experience in relevant technologies. Lacks depth in complex architectures.'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440002' AND q.text LIKE '%agile methodologies%'
            THEN 'Limited experience in agile methodologies. Knows basic concepts but lacks practical experience in advanced ceremonies. Improvement area identified.'
        -- Anna Martinez feedback
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440003' AND q.text LIKE '%model to apply%'
            THEN 'Exceptional response. Demonstrates deep knowledge of different algorithms and when to apply them. Mentions cross-validation and best practices.'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440003' AND q.text LIKE '%business-critical insights%'
            THEN 'Excellent example of business impact. Quantifies results and demonstrates understanding of commercial value of data analysis. Very well structured.'
        -- Louis Fernandez feedback
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440004' AND q.text LIKE '%programming languages%'
            THEN 'Basic knowledge appropriate for junior level. Shows initiative in self-learning. Needs more practical experience in collaborative projects.'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440004' AND q.text LIKE '%clean and maintainable%'
            THEN 'Basic understanding of good practices. Knows theoretical concepts but lacks practical application. Candidate with potential who requires mentoring.'
        -- Patricia Silva feedback
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440005' AND q.text LIKE '%design tools%'
            THEN 'Excellent knowledge of modern tools. Well justifies tool selection and understands collaborative advantages. Very professional.'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440005' AND q.text LIKE '%user-centered%'
            THEN 'Very solid user-centered design methodology. Mentions research, validation and testing. Understands the importance of real data in design decisions.'
        -- Robert Morales feedback
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440006' AND q.text LIKE '%CI/CD pipelines%'
            THEN 'Good experience with CI/CD tools. Includes testing and quality gates. Solid knowledge of containerization and orchestration.'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440006' AND q.text LIKE '%infrastructure as code%'
            THEN 'Correctly understands Infrastructure as Code. Practical experience with relevant tools. Applies good versioning practices.'
        -- Carmen Lopez feedback
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440007' AND q.text LIKE '%angry or dissatisfied%'
            THEN 'Excellent methodology for handling difficult customers. Demonstrates empathy and professionalism. Structured process and focus on communication.'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440007' AND q.text LIKE '%exceeded customer expectations%'
            THEN 'Exceptional example of customer service. Goes beyond expectations and generates additional value. Very impressive quantifiable result.'
        -- Diego Herrera feedback
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440008' AND q.text LIKE '%financial forecasting%'
            THEN 'Solid methodology for forecasting. Mentions appropriate techniques and relevant tools. Includes sensitivity analysis, which is excellent.'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440008' AND q.text LIKE '%financial risk%'
            THEN 'Good example of risk identification and mitigation. Appropriate solution proposal with quantified results. Could improve in initial impact analysis.'
        ELSE 'Standard response with room for improvement.'
    END as llm_feedback,
    CASE
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440001' THEN NOW() - INTERVAL '29 days'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440002' THEN NOW() - INTERVAL '24 days'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440003' THEN NOW() - INTERVAL '19 days'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440004' THEN NOW() - INTERVAL '14 days'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440005' THEN NOW() - INTERVAL '9 days'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440006' THEN NOW() - INTERVAL '7 days'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440007' THEN NOW() - INTERVAL '4 days'
        WHEN rm.interview_id = '660e8400-e29b-41d4-a716-446655440008' THEN NOW() - INTERVAL '2 days'
        ELSE NOW() - INTERVAL '1 day'
    END as created_at
FROM responses_metadata rm
JOIN questions q ON rm.question_id = q.id
WHERE rm.interview_id IN (
    '660e8400-e29b-41d4-a716-446655440001',
    '660e8400-e29b-41d4-a716-446655440002',
    '660e8400-e29b-41d4-a716-446655440003',
    '660e8400-e29b-41d4-a716-446655440004',
    '660e8400-e29b-41d4-a716-446655440005',
    '660e8400-e29b-41d4-a716-446655440006',
    '660e8400-e29b-41d4-a716-446655440007',
    '660e8400-e29b-41d4-a716-446655440008'
);