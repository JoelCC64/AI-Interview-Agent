"""
Test script para el endpoint save-candidate
"""
import requests
import json

def test_save_candidate_endpoint():
    """Test del endpoint save-candidate"""
    
    base_url = "http://localhost:8001/api/v1"
    
    # 1. Primero crear una interview instance
    print("🔧 Paso 1: Creando interview instance...")
    
    interview_data = {
        "thread_id": "test-interview-candidate-123"
    }
    
    response = requests.post(f"{base_url}/save-instance", json=interview_data)
    
    if response.status_code == 200:
        interview_result = response.json()
        print(f"✅ Interview creada: {interview_result['interview_id']}")
        print(f"   User ID inicial: {interview_result['user_id']}")
        
        # 2. Ahora crear un candidato
        print("\n🔧 Paso 2: Creando candidato...")
        
        candidate_data = {
            "name": "Juan Carlos Pérez",
            "interview_id": interview_result['interview_id']
        }
        
        candidate_response = requests.post(f"{base_url}/save-candidate", json=candidate_data)
        
        if candidate_response.status_code == 200:
            candidate_result = candidate_response.json()
            print(f"✅ Candidato creado exitosamente:")
            print(f"   User ID: {candidate_result['user_id']}")
            print(f"   Nombre: {candidate_result['name']}")
            print(f"   Email: {candidate_result['email']}")
            print(f"   Interview ID: {candidate_result['interview_id']}")
            print(f"   Mensaje: {candidate_result['message']}")
            
            # 3. Test con candidato duplicado
            print("\n🔧 Paso 3: Probando candidato duplicado...")
            
            duplicate_response = requests.post(f"{base_url}/save-candidate", json=candidate_data)
            
            if duplicate_response.status_code == 200:
                duplicate_result = duplicate_response.json()
                print(f"✅ Manejo de duplicado correcto:")
                print(f"   Mensaje: {duplicate_result['message']}")
            else:
                print(f"❌ Error en test de duplicado: {duplicate_response.status_code}")
                print(f"   Response: {duplicate_response.text}")
            
        else:
            print(f"❌ Error creando candidato: {candidate_response.status_code}")
            print(f"   Response: {candidate_response.text}")
            
    else:
        print(f"❌ Error creando interview: {response.status_code}")
        print(f"   Response: {response.text}")

def test_invalid_cases():
    """Test de casos inválidos"""
    print("\n🔧 Probando casos inválidos...")
    
    base_url = "http://localhost:8001/api/v1"
    
    # Test con interview_id que no existe
    invalid_data = {
        "name": "Test User",
        "interview_id": "interview-que-no-existe"
    }
    
    response = requests.post(f"{base_url}/save-candidate", json=invalid_data)
    
    if response.status_code == 500:
        print("✅ Error 500 correcto para interview_id inexistente")
    else:
        print(f"⚠️ Respuesta inesperada: {response.status_code}")
        print(f"   Response: {response.text}")

if __name__ == "__main__":
    print("🚀 Iniciando tests del endpoint save-candidate...\n")
    
    try:
        test_save_candidate_endpoint()
        test_invalid_cases()
        print("\n🎉 Tests completados!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: No se puede conectar al servidor.")
        print("   Asegúrate de que la aplicación esté ejecutándose en http://localhost:8001")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
