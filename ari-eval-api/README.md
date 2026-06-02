To run the evaluation module:
1. Create a venv
2. Install the requirements.txt
4. Create the .env file like this
    GEMINI_API_KEY="API_KEY"
    DATABASE_URL="postgresql+psycopg2://postgres:PASSWORD@localhost:5432/second_chance_db"
    USE_MOCK_DB="False"
5. Be sure if you want to use db_client_mock or db_client to use the real data
6. Get your api key from gemini and set it in the .evn
7. Start the module using this command in the terminal:
    uvicorn evaluation_api:app --reload --host 0.0.0.0 --port 8000
8. Go to the http://localhost:8000/docs to test 
