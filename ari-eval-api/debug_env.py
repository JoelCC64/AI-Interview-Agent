import os
from dotenv import load_dotenv

print("🔍 ANTES de cargar .env:")
print(f"GEMINI_API_KEY: '{os.getenv('GEMINI_API_KEY')}'")
print(f"USE_MOCK_DB: '{os.getenv('USE_MOCK_DB')}'")
print(f"DATABASE_URL: '{os.getenv('DATABASE_URL')}'")

print("\n📄 Contenido del archivo .env:")
try:
    with open('.env', 'r') as f:
        content = f.read()
        print(content)
except Exception as e:
    print(f"❌ Error leyendo .env: {e}")

print("\n🔄 Cargando .env SIN override...")
load_dotenv()
print(f"GEMINI_API_KEY: '{os.getenv('GEMINI_API_KEY')}'")
print(f"USE_MOCK_DB: '{os.getenv('USE_MOCK_DB')}'")

print("\n🔄 Cargando .env CON override=True...")
load_dotenv(override=True)
print(f"GEMINI_API_KEY: '{os.getenv('GEMINI_API_KEY')}'")
print(f"USE_MOCK_DB: '{os.getenv('USE_MOCK_DB')}'")

print("\n🔍 Variables de entorno que contienen 'GEMINI' o 'MOCK':")
for key, value in os.environ.items():
    if 'GEMINI' in key.upper() or 'MOCK' in key.upper():
        print(f"{key}: '{value}'")
