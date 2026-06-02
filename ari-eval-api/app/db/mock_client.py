from typing import Optional, Dict, Any
from datetime import datetime

class DBClientMock:
    def __init__(self):
        print("--- [MOCK DB CLIENT] Inicializado en modo de prueba ---")
        self.questions_data = {
            1: {
                'question': '¿Qué es JavaScript?',
                'correct_answer': 'JavaScript es un lenguaje de programación interpretado, de alto nivel y dinámico.',
                'ponderation': 2
            },
            2: {
                'question': '¿Qué es una función en programación?',
                'correct_answer': 'Una función es un bloque de código reutilizable que realiza una tarea específica.',
                'ponderation': 1
            }
        }
    
        self.interviews = {}
        self.response_counter = 1

    def get_question_details_by_id(self, question_id: int) -> Optional[Dict[str, Any]]:
        return self.questions_data.get(question_id)

    def create_interview_instance(self, thread_id: str) -> Optional[Dict[str, Any]]:
        """
        Simula la creación de una interview
        """
        print(f"[MOCK] Simulando creación de interview para thread_id: {thread_id}")
        
        if thread_id in self.interviews:
            existing = self.interviews[thread_id]
            print(f"[MOCK] Interview {thread_id} ya existe")
            return {
                **existing,
                'already_exists': True
            }
        
        new_interview = {
            'interview_id': thread_id,
            'user_id': 1, 
            'status': 'OPEN',
            'created_at': datetime.now(),
            'already_exists': False
        }
        
        self.interviews[thread_id] = new_interview
        
        print(f"[MOCK] Interview {thread_id} creada exitosamente")
        return new_interview

    def update_evaluation_results(self, evaluation_data: Dict[str, Any]) -> bool:
        print(f"[MOCK] Simulando guardado de evaluación:")
        print(f"   - Interview ID: {evaluation_data['interview_id']}")
        print(f"   - Question ID: {evaluation_data['question_id']}")
        print(f"   - Score: {evaluation_data['score']}")
        print(f"   - Calc Score: {evaluation_data['calc_score']}")
        print(f"   - Feedback: {evaluation_data['feedback'][:50]}...")
        
        evaluation_data['response_id'] = self.response_counter
        self.response_counter += 1
        
        return True

    def create_candidate_and_update_interview(self, name: str, interview_id: str) -> Optional[Dict[str, Any]]:
        """
        Simula la creación de un candidato y actualización de interview
        """
        print(f"[MOCK] Simulando creación de candidato '{name}' para interview: {interview_id}")
        
        if interview_id not in self.interviews:
            print(f"[MOCK] Interview {interview_id} no encontrada")
            return None
        
        import re
        email_base = name.lower().replace(" ", ".").replace("ñ", "n")
        email_base = re.sub(r'[^a-z0-9.]', '', email_base)
        candidate_email = f"{email_base}@candidate.com"
        
        user_id = len(self.interviews) + 100  
        
        self.interviews[interview_id]['user_id'] = user_id
        
        result = {
            'user_id': user_id,
            'interview_id': interview_id,
            'name': name.strip(),
            'email': candidate_email,
            'created_at': datetime.now(),
            'already_exists': False
        }
        
        print(f"[MOCK] Candidato creado: {name} ({candidate_email}) con ID: {user_id}")
        print(f"[MOCK] Interview {interview_id} actualizada con user_id: {user_id}")
        
        return result

    def update_interview_score(self, interview_id: str, score_to_add: float) -> bool:
        """
        Simula la actualización del score total de manera acumulativa
        """
        print(f"📊 [MOCK] Actualizando score para interview: {interview_id} (+{score_to_add})")
        
        # Verificar que la interview existe
        if interview_id not in self.interviews:
            print(f"❌ [MOCK] Interview {interview_id} no encontrada")
            return False
        
        # Obtener score actual (si no existe, inicializar en 0.0)
        current_score = self.interviews[interview_id].get('score_total', 0.0)
        new_total_score = current_score + score_to_add
        
        # Actualizar el score total
        self.interviews[interview_id]['score_total'] = new_total_score
        
        # Actualizar status si está en 'OPEN'
        if self.interviews[interview_id].get('status') == 'OPEN':
            self.interviews[interview_id]['status'] = 'IN_PROGRESS'
            print(f"📋 [MOCK] Status cambiado de OPEN a IN_PROGRESS")
        
        print(f"✅ [MOCK] Score actualizado: {current_score} + {score_to_add} = {new_total_score}")
        print(f"✅ [MOCK] Status actual: {self.interviews[interview_id]['status']}")
        
        return True