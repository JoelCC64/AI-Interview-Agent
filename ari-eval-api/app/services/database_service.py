from app.db.client import DBClient
from app.db.mock_client import DBClientMock
from typing import Dict, Any, Optional

class DatabaseService:
    def __init__(self, use_mock: bool = False):
        if use_mock:
            self.db_connector = DBClientMock()
            print("\n--- [TEST MODE] Using DBClientMock ---\n")
        else:
            self.db_connector = DBClient()
            print("\n--- [NORMAL MODE] Using DBClient Postgres ---\n")

    def get_question_details_by_id(self, question_id: int) -> Optional[Dict[str, Any]]:
        """Gets the details of a question by its ID"""
        return self.db_connector.get_question_details_by_id(question_id)

    def create_interview_instance(self, thread_id: str) -> Optional[Dict[str, Any]]:
        """Creates a new interview instance in the database"""
        return self.db_connector.create_interview_instance(thread_id)

    def update_evaluation_results(self, evaluation_data: Dict[str, Any]) -> bool:
        """saves the evaluation results in the database"""
        return self.db_connector.update_evaluation_results(evaluation_data)

    def get_interview_status(self, interview_id: str) -> Optional[Dict[str, Any]]:
        """Gets the status of an interview by its ID"""
        if hasattr(self.db_connector, 'get_interview_status'):
            return self.db_connector.get_interview_status(interview_id)
        return None

    def create_candidate_and_update_interview(self, name: str, interview_id: str) -> Optional[Dict[str, Any]]:
        """Creates a new candidate/user and updates the interview with the user_id"""
        return self.db_connector.create_candidate_and_update_interview(name, interview_id)

    def update_interview_score(self, interview_id: str, score_to_add: float) -> bool:
        """Updates the interview score_total by adding the new score (accumulative)"""
        return self.db_connector.update_interview_score(interview_id, score_to_add)