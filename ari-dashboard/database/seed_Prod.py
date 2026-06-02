from sqlalchemy.orm import Session
from sqlalchemy import select
from database.db import engine
from database.models import JobPosition, Question, User

# Crear sesión
session = Session(bind=engine)

# Insertar usuario anónimo si no existe
print(" Verificando existencia de usuario anónimo...")
anonymous_user = session.scalar(select(User).where(User.email == "anonymous@example.com"))
if not anonymous_user:
    print(" Insertando usuario anónimo...")
    anonymous_user = User(
        full_name="Anonymous",
        email="anonymous@example.com"
    )
    session.add(anonymous_user)
    session.commit()
else:
    print(" Usuario anónimo ya existe.")

# Crear nueva Job Position: Data Engineer
data_engineer = JobPosition(
    title="Data Engineer",
    description="Responsible for designing, building, and maintaining data pipelines and architectures."
)
session.add(data_engineer)
session.commit()  # Para obtener el ID

# Preguntas técnicas nivel medio para Data Engineer
questions_by_title = [
    {
        "text": "What is the difference between a Data Warehouse and a Data Lake?",
        "expected_response": "A data warehouse is usually for structured data and reporting, while a data lake can hold different types of data for more flexible use.",
    },
    {
        "text": "Explain the role of Apache Airflow in data engineering.",
        "expected_response": "Airflow helps to schedule and manage data workflows or tasks automatically.",
    },
    {
        "text": "How would you optimize a slow SQL query on a large dataset?",
        "expected_response": "Some ways include making the query more efficient or helping the database find the data faster.",
    },
    {
        "text": "Describe the ETL process and its typical stages.",
        "expected_response": "ETL means getting data, changing it to fit your needs, and then saving it somewhere useful.",
    },
    {
        "text": "What is the purpose of partitioning in big data systems?",
        "expected_response": "Partitioning is a way to break big data into smaller parts so it's faster to handle or search.",
    }
]

# Insertar preguntas asociadas al Job Position recién creado
for q in questions_by_title:
    question = Question(
        text=q["text"],
        expected_response=q["expected_response"],
        job_position_id=data_engineer.id,
        relevance_weight=4 # Aquí quedamos que sería 4 
    )
    session.add(question)

session.commit()
session.close()

print(" Usuario anónimo, Data Engineer position y preguntas insertadas correctamente.")
