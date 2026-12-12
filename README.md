# Event Ticket Booking System
REST API built with FastAPI, SQLite and JWT. **The React frontend is not built yet.**

## Run
    cd backend
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    export JWT_SECRET="replace-with-32-or-more-random-characters"
    uvicorn app.main:create_app --factory --reload

API docs: http://localhost:8000/docs
To make an admin, register first, then run `python -m app.make_admin you@example.com`.

## Design notes
- Money is stored as integer cents (`price_cents`). Times need a timezone and are stored in UTC.
- Events with bookings cannot be deleted, so booking records are preserved.
- Search parameters: name, venue, category, date_from, date_to, min_price, max_price.

## Test report
`cd backend && python -m pytest --cov=app`

```
.................                                                        [100%]
================================ tests coverage ================================
_______________ coverage: platform linux, python 3.12.3-final-0 ________________

Name                Stmts   Miss  Cover
---------------------------------------
app/__init__.py         0      0   100%
app/auth.py            43      3    93%
app/bookings.py        35      1    97%
app/db.py              12      0   100%
app/events.py          59      0   100%
app/main.py            16      0   100%
app/make_admin.py       7      1    86%
---------------------------------------
TOTAL                 172      5    97%
17 passed in 3.61s
```

## Screenshots
To be added with the frontend.

## My AI Usage
- Tool: Claude (Anthropic), in the Claude chat app.
- Use: Claude wrote the backend tests, implementation and this README from the assessment PDF.
- Reflection: _to be written by me._
