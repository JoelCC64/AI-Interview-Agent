# db_client_mock.py
import uuid # Necesario para simular UUIDs si se usan

class DBClientMock:
    def __init__(self):
        print("--- [MOCK DB CLIENT] Inicializado en modo de prueba. No se conectará a ninguna DB real. ---")
        # Este diccionario simula tu base de datos de preguntas
        # ¡Adaptado a los nombres de columnas de tu DB real!
        self.mock_questions_data = {
            'a1b2c3d4-e5f6-7890-1234-567890abcdef': { # Ejemplo de UUID para ID
                'id': uuid.UUID('a1b2c3d4-e5f6-7890-1234-567890abcdef'), # ID real como UUID
                'text': 'Explica el concepto de polimorfismo en programación orientada a objetos.', # Mapea a 'question'
                'job_position_id': uuid.UUID('b0c1d2e3-f4a5-6789-0123-456789abcdef'), # Un UUID de ejemplo para FK
                'relevance_weight': 4, # Mapea a 'ponderation'
                'expected_response': 'El polimorfismo permite que objetos de diferentes clases respondan a la misma llamada de método de una forma específica para su tipo. Se logra a través de la herencia y las interfaces, permitiendo que una variable de tipo base contenga referencias a objetos de clases derivadas y que el método invocado sea el de la clase real del objeto.', # Mapea a 'correct_answer'
                'notes': 'Pregunta clave sobre POO.',
                # created_at no es necesario aquí para el mock
            },
            'f5e4d3c2-b1a0-9876-5432-10fedcba9876': {
                'id': uuid.UUID('f5e4d3c2-b1a0-9876-5432-10fedcba9876'),
                'text': '¿Cuál es la diferencia principal entre SQL y NoSQL?',
                'job_position_id': uuid.UUID('b0c1d2e3-f4a5-6789-0123-456789abcdef'),
                'relevance_weight': 5,
                'expected_response': 'SQL son bases de datos relacionales con un esquema fijo, utilizan tablas y relaciones, y garantizan ACID (Atomicidad, Consistencia, Aislamiento, Durabilidad). NoSQL son bases de datos no relacionales, tienen esquemas flexibles (o sin esquema), están diseñadas para escalabilidad horizontal y Big Data, y priorizan la disponibilidad y la tolerancia a particiones (BASE).',
                'notes': 'Pregunta fundamental de bases de datos.',
            },
            # Agrega más preguntas de prueba aquí si lo necesitas
        }
        self.mock_saved_results = [] # Para simular el almacenamiento de los resultados

    def get_question_details_by_id(self, question_id: str):
        """
        Simula la obtención de detalles de una pregunta por su ID.
        Retorna los datos mapeados para compatibilidad con evaluation_api.py.
        """
        print(f"--- [MOCK DB] Obteniendo detalles para pregunta ID: {question_id} ---")
        raw_data = self.mock_questions_data.get(question_id)
        if raw_data:
            # Mapear los nombres de la DB a los nombres conceptuales que espera evaluation_api.py
            return {
                "id": str(raw_data['id']),
                "question": raw_data['text'],
                "ponderation": raw_data['relevance_weight'],
                "correct_answer": raw_data['expected_response'],
                # No se necesitan otras columnas para la evaluación
            }
        return None

    def update_evaluation_results(self, evaluation_data: dict):
        """
        Simula el envío de los resultados de la evaluación a las "tablas" mock.
        Ahora espera el diccionario completo como update_evaluation_results de DBClient.
        """
        print("\n--- [MOCK DB] Simulando ENVÍO de resultados a la base de datos: ---")
        print(f"  Simulando inserción en responses_metadata para Thread ID: {evaluation_data.get('thread_id')}, "
              f"Question ID: {evaluation_data.get('question_id')}, Answer: {evaluation_data.get('given_answer')}")
        print(f"  Simulando inserción en response_evaluations para Score LLM: {evaluation_data.get('score')}, "
              f"Puntuación Final: {evaluation_data.get('puntuacion_final')}, Feedback: {evaluation_data.get('feedback')}")

        # En un mock real podrías simular la creación de IDs y la inserción
        # Aquí, simplemente lo añadimos a la lista para ver que se recibió
        self.mock_saved_results.append(evaluation_data)
        print("--- [MOCK DB] Envío simulado completado. ---")
        return True