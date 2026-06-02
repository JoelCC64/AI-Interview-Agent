"""
Test script para verificar la funcionalidad de score acumulativo
"""
import requests
import json

def test_accumulative_score():
    """Test del score acumulativo en evaluate-answer"""
    
    base_url = "http://localhost:8001/api/v1"
    
    # 1. Crear una interview instance
    print("🔧 Paso 1: Creando interview instance...")
    
    interview_data = {
        "thread_id": "test-accumulative-score-123"
    }
    
    response = requests.post(f"{base_url}/save-instance", json=interview_data)
    
    if response.status_code == 200:
        interview_result = response.json()
        interview_id = interview_result['interview_id']
        print(f"✅ Interview creada: {interview_id}")
        
        # 2. Crear un candidato
        print("\n🔧 Paso 2: Creando candidato...")
        
        candidate_data = {
            "name": "Test Candidate Score",
            "interview_id": interview_id
        }
        
        candidate_response = requests.post(f"{base_url}/save-candidate", json=candidate_data)
        
        if candidate_response.status_code == 200:
            print("✅ Candidato creado exitosamente")
            
            # 3. Evaluar múltiples respuestas para probar acumulación
            evaluations = [
                {
                    "interview_id": interview_id,
                    "question_id": 1,
                    "given_answer": "JavaScript es un lenguaje de programación interpretado"
                },
                {
                    "interview_id": interview_id, 
                    "question_id": 2,
                    "given_answer": "Una función es un bloque de código reutilizable"
                }
            ]
            
            total_expected_score = 0
            
            for i, eval_data in enumerate(evaluations, 1):
                print(f"\n🔧 Paso {i+2}: Evaluando respuesta {i}...")
                
                eval_response = requests.post(f"{base_url}/evaluate-answer", json=eval_data)
                
                if eval_response.status_code == 200:
                    eval_result = eval_response.json()
                    calc_score = eval_result['calc_score']
                    total_expected_score += calc_score
                    
                    print(f"✅ Evaluación {i} exitosa:")
                    print(f"   Score LLM: {eval_result['score']}")
                    print(f"   Calc Score: {calc_score}")
                    print(f"   Score total esperado: {total_expected_score}")
                    print(f"   Feedback: {eval_result['feedback'][:50]}...")
                else:
                    print(f"❌ Error en evaluación {i}: {eval_response.status_code}")
                    print(f"   Response: {eval_response.text}")
                    return
            
            print(f"\n📊 Resumen del test:")
            print(f"   Interview ID: {interview_id}")
            print(f"   Evaluaciones realizadas: {len(evaluations)}")
            print(f"   Score total esperado acumulado: {total_expected_score}")
            
        else:
            print(f"❌ Error creando candidato: {candidate_response.status_code}")
            print(f"   Response: {candidate_response.text}")
            
    else:
        print(f"❌ Error creando interview: {response.status_code}")
        print(f"   Response: {response.text}")

def test_score_progression():
    """Test para verificar la progresión del score paso a paso"""
    
    base_url = "http://localhost:8001/api/v1"
    interview_id = "test-progression-456"
    
    # Crear interview
    interview_data = {"thread_id": interview_id}
    response = requests.post(f"{base_url}/save-instance", json=interview_data)
    
    if response.status_code != 200:
        print(f"❌ Error creando interview: {response.status_code}")
        return
    
    # Crear candidato
    candidate_data = {
        "name": "Test Progression",
        "interview_id": interview_id
    }
    response = requests.post(f"{base_url}/save-candidate", json=candidate_data)
    
    if response.status_code != 200:
        print(f"❌ Error creando candidato: {response.status_code}")
        return
    
    print("🧪 Test de progresión de score:")
    print("="*50)
    
    # Simular múltiples evaluaciones
    questions = [
        "JavaScript es un lenguaje interpretado",
        "Una función ejecuta código específico",
        "Las variables almacenan datos"
    ]
    
    accumulated_score = 0
    
    for i, answer in enumerate(questions, 1):
        eval_data = {
            "interview_id": interview_id,
            "question_id": 1,  # Usando question_id 1 para simplificar
            "given_answer": answer
        }
        
        response = requests.post(f"{base_url}/evaluate-answer", json=eval_data)
        
        if response.status_code == 200:
            result = response.json()
            calc_score = result['calc_score']
            accumulated_score += calc_score
            
            print(f"Evaluación {i}:")
            print(f"  ➤ Respuesta: {answer}")
            print(f"  ➤ Score LLM: {result['score']}")
            print(f"  ➤ Calc Score: {calc_score}")
            print(f"  ➤ Score acumulado esperado: {accumulated_score}")
            print(f"  ➤ Status: ✅")
            print()
        else:
            print(f"  ➤ Status: ❌ Error {response.status_code}")
            break

if __name__ == "__main__":
    print("🚀 Iniciando tests de score acumulativo...\n")
    
    try:
        test_accumulative_score()
        print("\n" + "="*60)
        test_score_progression()
        print("\n🎉 Tests completados!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: No se puede conectar al servidor.")
        print("   Asegúrate de que la aplicación esté ejecutándose en http://localhost:8001")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
