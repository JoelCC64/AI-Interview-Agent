
// Tabla de roles DELETE
Table roles {
  id uuid [pk]
  name varchar
  description text
  created_at timestamp
}

// Tabla de idiomas DELETE
Table languages {
  id uuid [pk]
  name varchar
  created_at timestamp
}

// Tabla de posiciones de trabajo oficiales
Table job_positions {
  id uuid [pk]
  title varchar
  description text
  department varchar DELETE
  created_at timestamp
}

// Usuarios
Table users {
  id uuid [pk] AUTO_INCREMENT
  supertokens_user_id varchar [unique] DELETE
  username varchar [unique] DELETE
  first_name varchar DELETE
  last_name varchar DELETE
  email varchar [unique] OPTIONAL
  profile_description text DELETE
  role_id uuid [ref: > roles.id] DELETE
  language_id uuid [ref: > languages.id] DELETE
  full_name varchar
  created_at timestamp
  updated_at timestamp
}

// Perfil extendido de usuarios DELETE
Table user_profiles {
  id uuid [pk]
  user_id uuid [unique, ref: > users.id]
  bio text
  experience_level varchar
  skills jsonb
  social_links jsonb
  avatar_url varchar
  phone varchar
  location varchar
  created_at timestamp
  updated_at timestamp
}

// Entrevistas
Table interviews {
  id uuid [pk] varchar [unique]  // Thread_id for the interview
  user_id uuid [ref: > users.id] OPTIONAL
  job_position_id uuid [ref: > job_positions.id] DELETE
  start_time timestamp DELETE
  end_time timestamp DELETE
  status varchar [note: "in_progress, completed, cancelled"] -> Default 'completed' OPTIONAL
  score_total int -> FLOAT DOUBLE DECIMAL(5,2) DEFAULT 0.0 (0 to 20) [1.5 + 2.8 ... = 12.7] 
  language_id uuid [ref: > languages.id] DELETE
  final_feedback text
  created_at timestamp
  updated_at timestamp
}

// Banco de preguntas (asociadas a job positions e idiomas)
Table questions {
  id uuid [pk] 
  text text
  job_position_id uuid [ref: > job_positions.id]
  relevance_weight int FLOAT
  expected_response varchar
  language_id uuid [ref: > languages.id] DELETE
  notes text OPTIONAL
  created_at timestamp
}

// Metadata de respuestas en una entrevista
Table responses_metadata {
  id uuid [pk]
  interview_id uuid [ref: > interviews.id] // thread_id
  question_id uuid [ref: > questions.id]
  is_interviewer boolean DELETE
  answer_text text 
  response_transcription text DELETE
  audio_url varchar DELETE
  question_order int DELETE
  created_at timestamp
  updated_at timestamp
}

// Evaluación por respuesta
Table response_evaluations {
  id uuid [pk]
  response_id uuid [ref: > responses_metadata.id]
  score int FLOAT DOUBLE DECIMAL(5,2) DEFAULT 0.0 (0 to 10)
  calc_score FLOAT DOUBLE DECIMAL(5,2) 
  llm_feedback text
  evaluator_type varchar [note: "'AI', 'Human', other."] DELETE
  created_at timestamp
}

Job Position Example: Machine Learning Engineer
Example: 
What is the purpose of Mlops? 4/20
Mlops (Machine Learning Operations) aims to streamline the deployment, monitoring, and management of machine learning models in production environments. It focuses on automating workflows, ensuring model reliability, and facilitating collaboration between data scientists and operations teams. By integrating DevOps practices into machine learning, MLOps enhances the scalability and efficiency of ML projects.

User answer: 
Mlops is about managing machine learning models in production, making sure they work well.

LLm response : Json [0-10]
{
    "score": 3,
    "feedback": "The answer captures the essence of MLOps but lacks depth in explaining its purpose and practices. It could benefit from mentioning automation, collaboration, and model reliability."
}

5 * (3/10) = 1.5 / 20

What is the purpose of Mlops? 4/20
Mlops (Machine Learning Operations) aims to streamline the deployment, monitoring, and management of machine learning models in production environments. It focuses on automating workflows, ensuring model reliability, and facilitating collaboration between data scientists and operations teams. By integrating DevOps practices into machine learning, MLOps enhances the scalability and efficiency of ML projects.

User answer: 
Mlops is about managing machine learning models in production, making sure they work well.

LLm response : Json [0-10]
{
    "score": 7,
    "feedback": "The answer captures the essence of MLOps but lacks depth in explaining its purpose and practices. It could benefit from mentioning automation, collaboration, and model reliability."
}

4 * (7/10) = 2.8 / 20

