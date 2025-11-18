## AI-Powered NLP Financial Assistant

An end-to-end AI chatbot that answers finance-related questions using a fine‑tuned FLAN‑T5 model, a curated Q&A knowledge base, and a React chat UI. The backend exposes a simple HTTP API for chat, while the frontend provides a clean, real‑time messaging experience.

### Features

- **Finance-focused Q&A**: Combines a curated `data/data.json` knowledge base with a fine‑tuned FLAN‑T5 model to answer user questions.
- **Hybrid retrieval + generation**:
  - Exact and fuzzy matching against known questions.
  - TF‑IDF + cosine similarity to find semantically similar questions.
  - FLAN‑T5 generation as a fallback when no close match is found.
- **Multi‑question handling**: Splits user input into multiple questions (including "and"/"also") and returns a structured list of responses.
- **Rate limiting and caching**: Uses `flask_limiter` and `flask_caching` to protect the API and improve performance.
- **Modern chat UI**: React frontend with typing indicator, message history, and clean styling.

### High‑Level Architecture

At a high level, the system works as follows:

- The **user** interacts with the **React chat UI** in `frontend/`.
- The frontend sends the text message to the **Flask backend** `/chat` endpoint.
- The backend:
  - Cleans and splits the text into one or more questions.
  - First tries to answer from the **curated Q&A dataset** using exact/fuzzy/semantic search.
  - Falls back to the **fine‑tuned FLAN‑T5 model** for generative answers when no good match exists.
- The backend returns one or more answers, which are rendered as messages in the chat UI.

This design keeps the client simple and concentrates NLP logic and model handling on the server side.

### Tech Stack

- **Backend**:
  - Python, Flask, Flask‑CORS
  - Transformers (FLAN‑T5), PyTorch
  - scikit‑learn (TF‑IDF, cosine similarity)
  - Flask‑Caching, Flask‑Limiter
- **Frontend**:
  - React (Create React App)
  - Axios for HTTP requests
  - CSS for styling

### Project Structure

```text
backend/
  app.py                # Flask API for /chat
  data/data.json        # Finance Q&A pairs
  flan_t5_qa_model/     # Fine‑tuned FLAN‑T5 model (ignored by git)
  strict_model/, strict_gpt2/, fine_tuned_gpt2/   # Other model checkpoints (ignored by git)
  services/price_service.py  # Example service module
  requirements.txt      # Python dependencies

frontend/
  src/App.js            # Chat UI logic
  src/components/       # Message / typing indicator components
  public/               # Static assets

.gitignore              # Ignores node_modules, virtualenvs, and large model folders
```

## Dataset

- The main dataset is stored in `backend/data/data.json`.
- The file is expected to have a structure similar to:

```json
{
  "qa_pairs": {
    "What is a mutual fund?": "A mutual fund pools money from many investors to purchase a diversified portfolio of securities.",
    "What is dollar cost averaging?": "Dollar-cost averaging is an investment strategy where you invest a fixed amount at regular intervals regardless of price."
  }
}
```

- **Question side**:
  - Short, clear, user‑style questions about investments, risk, trading, etc.
- **Answer side**:
  - Concise, educational explanations written in simple language.
- You can extend the dataset by adding new question–answer pairs to `qa_pairs`. After editing the file, restart the backend so the new data is loaded.

### Dataset Preprocessing

When the backend starts (`backend/app.py`):

- It loads `qa_pairs` into memory as Python dictionaries.
- It builds a `TfidfVectorizer` over all questions and pre‑computes `question_vectors`.
- Both exact string matches and fuzzy matches (`difflib.get_close_matches`) are used before falling back to TF‑IDF similarity.

This preprocessing happens once at startup to keep each request fast.

## Getting Started

### Prerequisites

- Python 3.9+ (recommended)
- Node.js 18+ and npm
- A GPU is recommended for faster model inference, but the app can run on CPU for testing.

## Backend Setup (Flask API)

From the `backend` directory:

```bash
cd backend

# (Optional but recommended) create a virtual environment
python -m venv .venv
source .venv/bin/activate    # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Model and Data

- Place or keep the fine‑tuned FLAN‑T5 model in `backend/flan_t5_qa_model/` (this folder is large and intentionally ignored by git).
- The Q&A knowledge base lives in `backend/data/data.json` under the `qa_pairs` key.
- The API loads these in `app.py` on startup.

### Run the Backend

```bash
cd backend
python app.py
```

By default the app runs in debug mode and listens on port `50001`. If you prefer a different port, update the `app.run` call at the bottom of `backend/app.py` and make sure the frontend uses the same URL.

## Model Training

Training scripts live in the `backend` directory (for example, `train.py`). A typical training workflow for fine‑tuning FLAN‑T5 looks like:

1. **Prepare training data**:
   - Convert the Q&A dataset (or a larger external dataset) into input–output pairs such as:
     - Input: `"question: What is a mutual fund?"`
     - Target: `"A mutual fund pools money from many investors..."`
   - Save this as a JSON/CSV file or a Hugging Face dataset.
2. **Configure training**:
   - Choose a base model (e.g. `google/flan-t5-base`).
   - Set hyperparameters: learning rate, batch size, max sequence length, number of epochs, etc.
3. **Run fine‑tuning**:
   - Use the `transformers` Trainer or a custom training loop in `train.py` to fine‑tune the model.
   - Periodically save checkpoints under `backend/flan_t5_qa_model/checkpoint-XXX/`.
4. **Export final model**:
   - Copy the best checkpoint to `backend/flan_t5_qa_model/` so `app.py` can load it via `T5Tokenizer.from_pretrained` and `T5ForConditionalGeneration.from_pretrained`.

> Note: Model folders contain large files and are ignored by Git. In production, store them in object storage or mount them in your deployment environment.

## Frontend Setup (React Chat UI)

From the `frontend` directory:

```bash
cd frontend
npm install
npm start
```

This will start the development server (typically on `http://localhost:3000`).

### Connecting Frontend and Backend

The frontend sends chat messages from `frontend/src/App.js` via Axios:

- Update the URL in the `axios.post(...)` call so the host and port match your backend, for example:
  - `http://localhost:50001/chat` if the backend is running on port 50001.

Once both servers are running and the URL is aligned, you can open the React app in your browser, ask finance‑related questions, and see responses streamed back from the Flask API.

## Testing

### Frontend Tests

- Run React tests from the `frontend` directory:

```bash
cd frontend
npm test
```

### Backend Tests

- The current backend does not yet include automated tests.
- When adding new Python features, it is recommended to:
  - Use `pytest` for unit/integration tests.
  - Organize tests under a `backend/tests/` directory.
  - Cover model loading, question splitting, similarity matching, and the `/chat` endpoint.

## Deployment Notes

- **Large models**: Model folders such as `flan_t5_qa_model/`, `strict_model/`, and `strict_gpt2/` are intentionally excluded from version control and should be stored or downloaded separately in your deployment environment.
- **Environment variables**:
  - For production, prefer configuration via environment variables (e.g., model paths, rate‑limit settings, cache configuration) and reference them in a dedicated `config.py` module.
- **Security and privacy**:
  - If you later extend this assistant with user accounts, logging, or analytics, ensure logs do not store sensitive financial information and consider GDPR/retention requirements.

## License

Add your preferred license here (for example, MIT) once you decide how the project should be shared.


