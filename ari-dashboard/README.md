Setup del Proyecto
Requisitos previos

Python 3.10.0
PostgreSQL instalado y corriendo

Pasos para configurar:
1. Instalar dependencias
pip install -r requirements.txt
2. Configurar base de datos
Crear archivo .env en la raíz del proyecto:
DATABASE_URL=postgresql+psycopg2://postgres:TU_PASSWORD@localhost:5432/postgres

⚠️ Reemplaza TU_PASSWORD con tu contraseña de PostgreSQL

  Para crear la base de datos desde 0 lo hacemos con python -m database.create_db   
3. Crear archivo __init__.py
tener el archivo database/__init__.py (puede estar vacío)
4. Poblar la base de datos
bashpython -m database.seed_Prod

Si ves el mensaje "Usuario anónimo, Data Engineer position y preguntas insertadas correctamente.", todo funcionó



La reportería se ejecuta con:
streamlit run app_streamlit.py




en .env debemos tener:
DATABASE_URL=postgresql+psycopg2://<usuario>:<contraseña>@<host>:<puerto>/<nombre_base_datos>
GEMINI_API_KEY = es la clave API para acceder a los modelos generativos de Google Gemini

