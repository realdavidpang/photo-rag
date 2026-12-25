"""Search package (M2): FastAPI app + web UI. Placeholder for now.

Planned shape:
    app.py       FastAPI app factory; GET / renders the search page,
                 GET /api/search?q=... returns ranked results as JSON
    templates/   one Jinja2 template for the search page
    static/      vanilla JS: debounce the input, fetch /api/search,
                 render an image grid. No React -- one page doesn't need it.

Why API-first: the /api/search endpoint is reusable (CLI, tests, future
mobile app), and 'design the API then the UI' is the system-design skill
you said you want to practice.
"""