import google.generativeai as genai
import os

class EvaluationModule:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("La API Key de Gemini no está configurada en .env")
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash-preview-05-20')#checar otro modelo xd

    def evaluate_answer(self, question, correct_answer, given_answer):
        """
        Evalúa la respuesta dada por el entrevistado usando el modelo LLM.

        Args:
            question (str): La pregunta original.
            correct_answer (str): La respuesta correcta esperada.
            given_answer (str): La respuesta dada por el entrevistado.

        Returns:
            tuple: Una tupla que contiene la puntuación (0-10) y el feedback.
                   Retorna (0, "Error en la evaluación") en caso de fallo.
        """
        prompt = f"""
        You are an interview answer evaluator. Your task is to score the response given by an interviewee and provide feedback.

        Question: "{question}"
        Expected Correct Answer: "{correct_answer}"
        Answer Given by Interviewee: "{given_answer}"

        Please evaluate the "Answer Given by Interviewee" based on the "Expected Correct Answer" and the "Question". Your evaluation must be 100% technically focused.
        The score must be an integer between 0 and 10, where 10 is a perfect answer and 0 is completely incorrect.
        The feedback should be concise and constructive, explaining why that score was given and how the answer could be improved.

        Your response must follow this EXACT format:

        Score: [0-10]
        Feedback: [Your feedback here]
        """
        try:
            response = self.model.generate_content(prompt)
            text_response = response.text.strip()

            # Parsear la respuesta xd
            puntuacion_line = next((line for line in text_response.split('\n') if line.startswith("Score:")), None)
            feedback_line = next((line for line in text_response.split('\n') if line.startswith("Feedback:")), None)

            if puntuacion_line and feedback_line:
                puntuacion_str = puntuacion_line.split(":")[1].strip()
                feedback = feedback_line.split(":", 1)[1].strip()
                try:
                    puntuacion = int(puntuacion_str)
                    if 0 <= puntuacion <= 10:
                        return puntuacion, feedback
                    else:
                        print(f"Advertencia: Puntuación fuera de rango (0-10): {puntuacion_str}. Retornando 0.")
                        return 0, "Error: Puntuación fuera de rango generada por el LLM."
                except ValueError:
                    print(f"Advertencia: No se pudo convertir la puntuación a entero: {puntuacion_str}. Retornando 0.")
                    return 0, "Error: Puntuación no numérica generada por el LLM."
            else:
                print(f"Error: No se pudo parsear la respuesta del LLM. Respuesta completa:\n{text_response}")
                return 0, "Error: Formato de respuesta del LLM inesperado."

        except Exception as e:
            print(f"Error al interactuar con el modelo Gemini: {e}")
            return 0, "Error en la evaluación por el modelo LLM."