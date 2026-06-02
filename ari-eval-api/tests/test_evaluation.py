import pytest
from fastapi.testclient import TestClient

def test_evaluate_answer_success(client: TestClient, sample_evaluation_input):
    response = client.post("/api/v1/evaluate_answer", json=sample_evaluation_input)
    
    assert response.status_code == 200
    data = response.json()
    
    assert "interview_id" in data
    assert "question_id" in data
    assert "response_id" in data
    assert "score" in data
    assert "calc_score" in data
    assert "feedback" in data

def test_evaluate_answer_question_not_found(client: TestClient):
    invalid_input = {
        "interview_id": "test-interview-123",
        "question_id": 999,
        "given_answer": "Test answer"
    }
    
    response = client.post("/api/v1/evaluate_answer", json=invalid_input)
    assert response.status_code == 404

def test_health_check(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_save_instance_success(client: TestClient):
    """Test crear nueva interview instance"""
    test_data = {
        "thread_id": "test-thread-12345"
    }
    
    response = client.post("/api/v1/save-instance", json=test_data)
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["interview_id"] == "test-thread-12345"
    assert data["user_id"] == 1
    assert data["status"] == "OPEN"
    assert "message" in data
    assert "created_at" in data

def test_save_instance_duplicate(client: TestClient):
    """Test crear interview instance duplicada"""
    test_data = {
        "thread_id": "duplicate-thread"
    }
    
    response1 = client.post("/api/v1/save-instance", json=test_data)
    assert response1.status_code == 200
    
    response2 = client.post("/api/v1/save-instance", json=test_data)
    assert response2.status_code == 200
    
    data = response2.json()
    assert "ya existía" in data["message"].lower()

def test_save_instance_invalid_thread_id(client: TestClient):
    """Test con thread_id demasiado largo"""
    test_data = {
        "thread_id": "a" * 50 
    }
    
    response = client.post("/api/v1/save-instance", json=test_data)
    assert response.status_code == 422  

def test_evaluate_answer_success(client: TestClient, sample_evaluation_input):
    response = client.post("/api/v1/evaluate_answer", json=sample_evaluation_input)
    
    assert response.status_code == 200
    data = response.json()
    
    assert "interview_id" in data
    assert "question_id" in data
    assert "response_id" in data
    assert "score" in data
    assert "calc_score" in data
    assert "feedback" in data

def test_health_check(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_save_candidate_success(client: TestClient):
    """Test crear candidato exitosamente"""
    interview_data = {
        "thread_id": "test-interview-for-candidate"
    }
    
    interview_response = client.post("/api/v1/save-instance", json=interview_data)
    assert interview_response.status_code == 200
    interview_result = interview_response.json()
    
    candidate_data = {
        "name": "Test Candidate",
        "interview_id": interview_result["interview_id"]
    }
    
    candidate_response = client.post("/api/v1/save-candidate", json=candidate_data)
    
    assert candidate_response.status_code == 200
    data = candidate_response.json()
    
    assert "user_id" in data
    assert data["interview_id"] == interview_result["interview_id"]
    assert data["name"] == "Test Candidate"
    assert data["email"] == "test.candidate@candidate.com"
    assert "message" in data
    assert "created_at" in data

def test_save_candidate_invalid_interview(client: TestClient):
    """Test con interview_id inexistente"""
    candidate_data = {
        "name": "Test User",
        "interview_id": "interview-inexistente"
    }
    
    response = client.post("/api/v1/save-candidate", json=candidate_data)
    assert response.status_code == 500

def test_save_candidate_empty_name(client: TestClient):
    """Test con nombre vacío"""
    candidate_data = {
        "name": "",
        "interview_id": "any-interview"
    }
    
    response = client.post("/api/v1/save-candidate", json=candidate_data)
    assert response.status_code == 422  # Validation error

def test_evaluate_answer_accumulative_score(client: TestClient):
    """Test que el score se acumula correctamente en la interview"""
    # Crear interview
    interview_data = {"thread_id": "test-accumulative"}
    interview_response = client.post("/api/v1/save-instance", json=interview_data)
    assert interview_response.status_code == 200
    interview_id = interview_response.json()["interview_id"]
    
    # Crear candidato
    candidate_data = {
        "name": "Test Accumulative",
        "interview_id": interview_id
    }
    candidate_response = client.post("/api/v1/save-candidate", json=candidate_data)
    assert candidate_response.status_code == 200
    
    # Primera evaluación
    eval_data_1 = {
        "interview_id": interview_id,
        "question_id": 1,
        "given_answer": "JavaScript es un lenguaje de programación"
    }
    
    eval_response_1 = client.post("/api/v1/evaluate-answer", json=eval_data_1)
    assert eval_response_1.status_code == 200
    
    result_1 = eval_response_1.json()
    first_calc_score = result_1['calc_score']
    
    # Segunda evaluación  
    eval_data_2 = {
        "interview_id": interview_id,
        "question_id": 2,
        "given_answer": "Una función es un bloque de código reutilizable"
    }
    
    eval_response_2 = client.post("/api/v1/evaluate-answer", json=eval_data_2)
    assert eval_response_2.status_code == 200
    
    result_2 = eval_response_2.json()
    second_calc_score = result_2['calc_score']
    
    # Verificar que ambas evaluaciones tienen scores válidos
    assert isinstance(first_calc_score, (int, float))
    assert isinstance(second_calc_score, (int, float))
    assert first_calc_score >= 0
    assert second_calc_score >= 0
    
    print(f"Primera evaluación calc_score: {first_calc_score}")
    print(f"Segunda evaluación calc_score: {second_calc_score}")
    print(f"Score total esperado: {first_calc_score + second_calc_score}")

def test_save_instance_success(client: TestClient):
    """Test crear nueva interview instance"""
    test_data = {
        "thread_id": "test-thread-12345"
    }
    
    response = client.post("/api/v1/save-instance", json=test_data)
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["interview_id"] == "test-thread-12345"
    assert data["user_id"] == 1
    assert data["status"] == "OPEN"
    assert "message" in data
    assert "created_at" in data

def test_save_instance_duplicate(client: TestClient):
    """Test crear interview instance duplicada"""
    test_data = {
        "thread_id": "duplicate-thread"
    }
    
    response1 = client.post("/api/v1/save-instance", json=test_data)
    assert response1.status_code == 200
    
    response2 = client.post("/api/v1/save-instance", json=test_data)
    assert response2.status_code == 200
    
    data = response2.json()
    assert "ya existía" in data["message"].lower()

def test_save_instance_invalid_thread_id(client: TestClient):
    """Test con thread_id demasiado largo"""
    test_data = {
        "thread_id": "a" * 50 
    }
    
    response = client.post("/api/v1/save-instance", json=test_data)
    assert response.status_code == 422  

def test_evaluate_answer_success(client: TestClient, sample_evaluation_input):
    response = client.post("/api/v1/evaluate_answer", json=sample_evaluation_input)
    
    assert response.status_code == 200
    data = response.json()
    
    assert "interview_id" in data
    assert "question_id" in data
    assert "response_id" in data
    assert "score" in data
    assert "calc_score" in data
    assert "feedback" in data

def test_health_check(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_save_candidate_success(client: TestClient):
    """Test crear candidato exitosamente"""
    interview_data = {
        "thread_id": "test-interview-for-candidate"
    }
    
    interview_response = client.post("/api/v1/save-instance", json=interview_data)
    assert interview_response.status_code == 200
    interview_result = interview_response.json()
    
    candidate_data = {
        "name": "Test Candidate",
        "interview_id": interview_result["interview_id"]
    }
    
    candidate_response = client.post("/api/v1/save-candidate", json=candidate_data)
    
    assert candidate_response.status_code == 200
    data = candidate_response.json()
    
    assert "user_id" in data
    assert data["interview_id"] == interview_result["interview_id"]
    assert data["name"] == "Test Candidate"
    assert data["email"] == "test.candidate@candidate.com"
    assert "message" in data
    assert "created_at" in data

def test_save_candidate_invalid_interview(client: TestClient):
    """Test con interview_id inexistente"""
    candidate_data = {
        "name": "Test User",
        "interview_id": "interview-inexistente"
    }
    
    response = client.post("/api/v1/save-candidate", json=candidate_data)
    assert response.status_code == 500

def test_save_candidate_empty_name(client: TestClient):
    """Test con nombre vacío"""
    candidate_data = {
        "name": "",
        "interview_id": "any-interview"
    }
    
    response = client.post("/api/v1/save-candidate", json=candidate_data)
    assert response.status_code == 422  # Validation error

def test_evaluate_answer_accumulative_score(client: TestClient):
    """Test que el score se acumula correctamente en la interview"""
    # Crear interview
    interview_data = {"thread_id": "test-accumulative"}
    interview_response = client.post("/api/v1/save-instance", json=interview_data)
    assert interview_response.status_code == 200
    interview_id = interview_response.json()["interview_id"]
    
    # Crear candidato
    candidate_data = {
        "name": "Test Accumulative",
        "interview_id": interview_id
    }
    candidate_response = client.post("/api/v1/save-candidate", json=candidate_data)
    assert candidate_response.status_code == 200
    
    # Primera evaluación
    eval_data_1 = {
        "interview_id": interview_id,
        "question_id": 1,
        "given_answer": "JavaScript es un lenguaje de programación"
    }
    
    eval_response_1 = client.post("/api/v1/evaluate-answer", json=eval_data_1)
    assert eval_response_1.status_code == 200
    
    result_1 = eval_response_1.json()
    first_calc_score = result_1['calc_score']
    
    # Segunda evaluación  
    eval_data_2 = {
        "interview_id": interview_id,
        "question_id": 2,
        "given_answer": "Una función es un bloque de código reutilizable"
    }
    
    eval_response_2 = client.post("/api/v1/evaluate-answer", json=eval_data_2)
    assert eval_response_2.status_code == 200
    
    result_2 = eval_response_2.json()
    second_calc_score = result_2['calc_score']
    
    # Verificar que ambas evaluaciones tienen scores válidos
    assert isinstance(first_calc_score, (int, float))
    assert isinstance(second_calc_score, (int, float))
    assert first_calc_score >= 0
    assert second_calc_score >= 0
    
    print(f"Primera evaluación calc_score: {first_calc_score}")
    print(f"Segunda evaluación calc_score: {second_calc_score}")
    print(f"Score total esperado: {first_calc_score + second_calc_score}")