## CustTcare Service Command Center

Multi-channel triage workspace that:

- Authenticates owners and employees (per service group) via React + Flask.
- Captures issues from the public web portal and inbound email.
- Classifies each request with Ollama locally, then stores the outcome as training data.
- Automatically trains a scikit-learn model once enough labeled samples exist and switches classification to the new model.
- Notifies customers by email when an issue is closed.

### Directory layout

- `backend/` &mdash; Flask API, SQLAlchemy models, Ollama + ML pipeline, mail ingestion, notifications.
- `frontend/` &mdash; Vite + React UI for customers, owners, and service groups.
- `scripts/` &mdash; helpers to poll inboxes or retrain the ML fallback.
- `data/` &mdash; default SQLite storage (ignored from repo).

### Backend

1. Create a virtual env and install dependencies:
   ```bash
   cd backend
   python -m venv .venv
   .\.venv\Scripts\activate  # PowerShell
   pip install -r requirements.txt
   ```
2. Copy `env.example` to `.env` and fill in secrets (IMAP/SMTP optional during local dev).
3. Start Ollama locally and ensure the requested model is pulled (`ollama pull llama3.1:8b` or change `OLLAMA_MODEL`).
4. Run the API:
   ```bash
   flask --app app run --debug
   ```
5. Optional background services:
   - `python ..\scripts\mail_watcher.py` to ingest emails periodically.
   - `python ..\scripts\train_ml_model.py` to force a classical ML retrain.

### Frontend

1. Install deps and run dev server:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
2. The Vite dev server proxies `/api/*` calls to Flask on port 5000.

### Key flows

- **Owner onboarding**: adds company + service groups, shares auto-generated company code.
- **Employee onboarding**: enters company code, selects group, receives login.
- **Issue intake**:
  - Customers submit via `/customer` page.
  - Email ingestion scripts push content to `/api/issues/classify`.
  - LLM predicts group, persists issue + training sample.
  - After `MIN_TRAINING_SAMPLES`, `classification_engine` trains a TF–IDF + LinearSVC model and switches to it automatically.
- **Resolution**: Agents close issues inside the dashboard, triggering customer email notifications.

### Mail integration

Configure IMAP credentials in `.env` and schedule `scripts/mail_watcher.py`. It reads unread messages, classifies them, and stores the resulting issues/training rows.

### Future improvements

- Role-based UI customization per service group.
- Advanced analytics (SLA timers, sentiment, auto-escalation).
- Drag/drop labeling studio for training data auditing.

