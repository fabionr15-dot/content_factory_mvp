# Frontend Prototype

## Overview
Static HTML/CSS/JS prototype for a premium luxury landscaping service in Cyprus.

## Structure
- `assets/css/` – design system and styles
- `assets/js/` – routing, UI logic, filters, forms, analytics
- `assets/img/placeholders/` – SVG placeholders
- `components/` – HTML fragments injected into pages
- `data/` – JSON datasets for services, projects, articles, FAQs
- `pages/` – site pages (index, services, projects, journal, contact, etc.)

## How to use
1. Open a terminal in `frontend_prototype`.
2. Run `python3 serve.py`.
3. Open `http://localhost:8000/pages/index.html`.
4. Navigate using the header links.
5. Test filters on Projects and Journal pages.
6. Use the Contact form; submission is simulated and stored in localStorage.

## Notes
- Do not open files via `file://` URLs. The prototype must be served over HTTP.
- All proof elements are placeholders: "Client feedback available on request".
- No backend or external libraries are required.
