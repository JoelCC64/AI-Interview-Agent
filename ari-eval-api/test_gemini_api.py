import os
import google.generativeai as genai
from dotenv import load_dotenv

# Forzar sobrescritura de variables del sistema
load_dotenv(override=True)

def test_gemini_api():
    """
    Script para probar la conexión y funcionamiento de la API de Gemini
    """
    print("🔍 Verificando configuración de Gemini API...")
    
    # 1. Verificar que la API Key existe
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ Error: GEMINI_API_KEY no está configurada en el archivo .env")
        return False
    
    print(f"✅ API Key encontrada: {api_key[:10]}...{api_key[-10:]}")
    
    try:
        # 2. Configurar Gemini
        print("🔧 Configurando Gemini...")
        genai.configure(api_key=api_key)
        
        # 3. Crear el modelo
        print("🤖 Creando modelo Gemini...")
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # 4. Test simple
        print("📝 Ejecutando test simple...")
        test_prompt = "Di 'Hola mundo' en español"
        response = model.generate_content(test_prompt)
        
        if response and response.text:
            print(f"✅ Test simple exitoso!")
            print(f"   Respuesta: {response.text.strip()}")
        else:
            print("❌ Test simple falló: No se recibió respuesta")
            return False
        
        # 5. Test de evaluación (similar al real)
        print("\n📊 Ejecutando test de evaluación...")
        evaluation_prompt = """
        You are an interview answer evaluator. Your task is to score the response given by an interviewee and provide feedback.

        Question: "¿Qué es JavaScript?"
        Expected Correct Answer: "JavaScript es un lenguaje de programación interpretado, de alto nivel y dinámico."
        Answer Given by Interviewee: "JavaScript es un lenguaje de programación para hacer páginas web interactivas."

        Please evaluate the "Answer Given by Interviewee" based on the "Expected Correct Answer" and the "Question". Your evaluation must be 100% technically focused.
        The score must be an integer between 0 and 10, where 10 is a perfect answer and 0 is completely incorrect.
        The feedback should be concise and constructive, explaining why that score was given and how the answer could be improved.

        Your response must follow this EXACT format:

        Score: [0-10]
        Feedback: [Your feedback here]
        """
        
        eval_response = model.generate_content(evaluation_prompt)
        
        if eval_response and eval_response.text:
            print(f"✅ Test de evaluación exitoso!")
            print(f"   Respuesta completa:")
            print(f"   {eval_response.text.strip()}")
            
            # Parsear la respuesta
            text_response = eval_response.text.strip()
            puntuacion_line = next((line for line in text_response.split('\n') if line.startswith("Score:")), None)
            feedback_line = next((line for line in text_response.split('\n') if line.startswith("Feedback:")), None)
            
            if puntuacion_line and feedback_line:
                puntuacion_str = puntuacion_line.split(":")[1].strip()
                feedback = feedback_line.split(":", 1)[1].strip()
                
                try:
                    puntuacion = int(puntuacion_str)
                    print(f"   Score parseado: {puntuacion}")
                    print(f"   Feedback parseado: {feedback}")
                    print("✅ Parseo exitoso!")
                except ValueError:
                    print(f"❌ Error parseando score: '{puntuacion_str}'")
                    return False
            else:
                print("❌ Error: Formato de respuesta incorrecto")
                return False
        else:
            print("❌ Test de evaluación falló: No se recibió respuesta")
            return False
        
        print("\n🎉 ¡Todos los tests de Gemini API pasaron exitosamente!")
        return True
        
    except Exception as e:
        print(f"❌ Error durante las pruebas: {e}")
        print(f"   Tipo de error: {type(e).__name__}")
        return False

def test_different_models():
    """
    Probar diferentes modelos de Gemini disponibles
    """
    print("\n🔍 Probando diferentes modelos de Gemini...")
    
    models_to_test = [
        'gemini-2.0-flash-exp',
        'gemini-1.5-flash',
        'gemini-1.5-pro',
        'gemini-pro'
    ]
    
    api_key = os.getenv("GEMINI_API_KEY")
    genai.configure(api_key=api_key)
    
    working_models = []
    
    for model_name in models_to_test:
        try:
            print(f"🤖 Probando modelo: {model_name}")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content("Di 'OK'")
            
            if response and response.text:
                print(f"✅ {model_name}: Funciona")
                working_models.append(model_name)
            else:
                print(f"❌ {model_name}: No funciona")
                
        except Exception as e:
            print(f"❌ {model_name}: Error - {e}")
    
    print(f"\n📊 Resumen:")
    print(f"   Modelos que funcionan: {working_models}")
    return working_models

if __name__ == "__main__":
    print("🚀 Iniciando tests de Gemini API...\n")
    
    # Test principal
    success = test_gemini_api()
    
    if success:
        # Test de modelos adicionales
        
        print("\n🎉 Tests completados exitosamente!")
    else:
        print("\n❌ Los tests fallaron. Verifica tu configuración.")
        print("\n🔧 Pasos para solucionar:")
        print("   1. Verifica que GEMINI_API_KEY esté correcta en .env")
        print("   2. Verifica que tengas conexión a internet")
        print("   3. Verifica que tu API key tenga permisos activos")
        print("   4. Intenta generar una nueva API key en Google AI Studio")
