# WorkspaceAgent

macOS activity monitoring and access management agent.

## Run

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -r portal/requirements.txt
python -m agent.main
```

Admin portal: http://127.0.0.1:8080

## Structure

- `agent/` — collectors, services, state, policies, controllers
- `portal/` — FastAPI admin portal (MVP)
- `agent/poc/` — macOS access control research prototypes
