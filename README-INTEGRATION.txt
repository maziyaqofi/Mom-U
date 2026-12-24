MOM-U frontend refresh
=====================

This package contains an updated frontend for the existing MOM-U FastAPI project.

Files:
- frontend/index.html
- frontend/css/style.css
- frontend/js/api.js
- frontend/js/app.js
- frontend/assets/momu-hero.webp

Integration:
1. Back up your current `frontend` folder.
2. Replace the project `frontend` folder with the `frontend` folder in this package.
3. Keep your existing backend files unchanged.
4. Run the app from the project root with your existing virtual environment:
   `uvicorn app.main:app --reload --port 8001`
5. Open `http://127.0.0.1:8001`.

The Medication flow retains the existing `/api/medications/verify` and `/api/medications/confirm` endpoints.
The Pregnancy interface calls:
- GET `/api/pregnancy/search?q=...&mode=hybrid&top_k=5`
- GET `/api/pregnancy/documents/{document_id}`

The Pregnancy UI expects the response shape already returned by the current backend:
`{ query, mode, total, results: [{ document_id, title, category, source, ... }] }`.

The hero photo is cropped from the visual reference you supplied for this design.
