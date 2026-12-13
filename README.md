# LLM Chat Assistant

A simple LLM chat application developed as part of the Cognify AI technical assessment. The application allows users to interact with Google Gemini through a chat interface that supports streamed responses and conversation history.

## Features

- Simple chat interface using Streamlit.
- Real-time streaming of LLM responses using FastAPI.
- Conversation memory using SQLite.
- Persistent chat history.
- Clear conversation history.
- Input validation and basic error handling.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| FastAPI | Backend and REST API |
| Streamlit | Frontend |
| Google Gemini | Large language model |
| SQLite | Database |
| Pydantic | Input validation |
| Pytest | Automated testing |

## Design Decisions

I chose FastAPI because it provides a straightforward way to build REST APIs and supports streaming responses through StreamingResponse.

Streamlit was chosen because it allows me to develop a simple chat interface using Python without requiring a separate JavaScript frontend.

SQLite was selected because the application only needs to manage a single chat session. It is lightweight and does not require a separate database server.

Google Gemini was chosen because it provides an accessible API and supports response streaming.

## How It Works

1. The user enters a message through the Streamlit interface.
2. The message is sent to the FastAPI backend.
3. The backend validates and stores the message in SQLite.
4. Previous messages are retrieved and sent to Gemini together with the current message.
5. Gemini generates a response in chunks, which are streamed to the frontend.
6. The complete response is stored in the database.

By including previous messages in each request to Gemini, the application allows the LLM to understand the context of the conversation.

## Project Structure

```text
llm-chat-assistant/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── llm.py
│   └── schemas.py
├── frontend/
│   └── app.py
├── tests/
│   ├── conftest.py
│   ├── test_schemas.py
│   ├── test_database.py
│   ├── test_llm.py
│   └── test_api.py
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/aaron-git1234/llm-chat-assistant.git
cd llm-chat-assistant
```

### 2. Create a virtual environment

Python 3.13 was used during development.

```bash
python -m venv .venv
```

Activate the virtual environment using Windows Git Bash:

```bash
source .venv/Scripts/activate
```

For macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the API key

Obtain a Gemini API key from Google AI Studio:

https://aistudio.google.com/apikey

Create a `.env` file in the project root and add:

```env
GEMINI_API_KEY=your_api_key_here
```

## Running the Application

Start the backend:

```bash
python -m uvicorn backend.main:app --reload
```

Open another terminal, activate the virtual environment and start the frontend:

```bash
python -m streamlit run frontend/app.py
```

Frontend: http://localhost:8501

Backend API documentation: http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Check backend status |
| GET | `/about` | Application information |
| POST | `/chat` | Send a message and stream the response |
| GET | `/history` | Retrieve conversation history |
| DELETE | `/history` | Clear conversation history |

## Testing

I used pytest to test individual components and verify that they work together correctly.

| Testing category | Number of tests |
|---|---:|
| Input validation | 6 |
| Database operations | 5 |
| LLM message formatting | 3 |
| API integration | 6 |
| **Total** | **20** |

The test cases were designed based on the main functionalities of the application. Both valid and invalid inputs were tested to ensure that the application behaves as expected.

A temporary database was used during testing to avoid modifying actual conversation history. Simulated LLM responses were used in API tests to make the results predictable without requiring actual Gemini API calls.

Manual testing was also performed to verify live response streaming, conversation memory and database persistence.

### Running the Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

## Limitations and Future Improvements

The application currently supports a single chat session.

Possible future improvements include:

- Support for multiple chat sessions.
- Improved handling of LLM API failures.
- Management of longer conversation histories.
- Docker deployment.

## Author

Aaron Tong