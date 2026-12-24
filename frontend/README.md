# MOM-U Frontend — Multi-page Redesign v2

## Structure
- `dashboard.html` — Dashboard
- `medication.html` — Medication Information
- `medical.html` — Medical Information
- `consultation.html` — Consultation
- `pregnancy.html` — Pregnancy Journey
- `personalization.html` — Personalization
- `nutrition.html` — Nutrition & Food
- `settings.html` — Account Settings

Each page is a separate HTML document. `js/layout.js` injects the shared sidebar and header, while the page-specific content is rendered independently in each page. The sidebar and header remain consistent during navigation.

## Run
Serve the `frontend` directory using the same static server setup as the existing project. Keep the backend API available at the same origin because `js/api.js` uses relative `/api/...` endpoints.

## API integration retained
- Medication: `/api/medications/verify`, `/api/medications/confirm`
- Pregnancy/medical article search: `/api/pregnancy/search`, `/api/pregnancy/documents/{document_id}`

## Prototype notes
- Profile, gestational age, EDD, calendar events and reminders currently use sample data.
- Consultation, Pregnancy Journey, Personalization, Nutrition & Food and Settings are UI starting points; they are not represented as completed backend features.
- The dashboard calendar navigation is client-side only. Add New reminder is a placeholder.
- Update sample data and connect it to authenticated user/profile data before production.
