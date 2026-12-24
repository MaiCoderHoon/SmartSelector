# SmartSchedule

Pick your academic section from a colour-coded timetable without comparing every row by hand.

Upload a screenshot of a section-wise faculty sheet where each cell is filled green, yellow, red or white according to how the faculty member is rated. SmartSchedule reads it with Google Gemini, scores every section and ranks them.

## Features

- Reads up to 5 PNG or JPG screenshots at once (10 MB each)
- Ranks all sections by a simple, fixed score
- Dashboard with score, colour and faculty charts
- Search by section or professor, filter by minimum score, hide sections with red
- Expand a section to see every faculty member in it

## How sections are scored

| Cell colour | Points |
| ----------- | ------ |
| Green       | +3     |
| Yellow      | +1     |
| White       | 0      |
| Red         | -2     |

Ties are broken by more greens, then fewer reds, then section name.

## How it works

1. The React app sends your images to the FastAPI backend.
2. The backend upscales and sharpens each image, then splits it into horizontal chunks.
3. Gemini extracts sections, courses, faculty and cell colours from each chunk.
4. The chunks are merged, cleaned, scored and ranked.

If any chunk cannot be read, the whole upload fails, so you never get a ranking with sections missing.

## Tech stack

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS, TanStack Query and Table, Recharts
- **Backend:** Python, FastAPI, Pydantic, Pillow, Google Gemini

## Getting started

You need Python 3.10 or newer, Node.js 20.19+ or 22.12+, and a [Gemini API key](https://aistudio.google.com/apikey).

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create `backend/.env`:

```
GEMINI_API_KEY=your_key_here
```

Start the server:

```bash
uvicorn app.main:app --reload
```

It runs at `http://localhost:8000`, with interactive API docs at `http://localhost:8000/docs`.

### Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. If the backend runs somewhere else, set `VITE_API_URL` in `frontend/.env`.

## API

| Method | Path       | Description |
| ------ | ---------- | ----------- |
| GET    | `/`        | Health check |
| POST   | `/upload/` | Multipart form with one or more `files`. Returns `statistics`, `topSections` (up to 10) and `rankings`. |

## Tests and build

```bash
# Backend, from backend/ with the virtual environment active
pip install pytest
python -m pytest tests

# Frontend, from frontend/
npm run lint
npm run build
```

The backend tests do not call Gemini, so they need no API key.

## Project structure

```
backend/
  app/
    api/         HTTP endpoints
    services/    image processing, Gemini parsing, validation, ranking, analytics
    schemas/     request and response models
  tests/
frontend/
  src/
    features/    upload and dashboard
docs/
```

## Known limitations

- Colour and text accuracy depend on Gemini and have not been benchmarked. Check the top sections against your original sheet.
- The image splitter assumes a sheet of about 60 rows with column headers at the top.
- CSV files can be selected but are not supported yet.
- The backend uses the `google-generativeai` package, which Google no longer updates. It should move to `google-genai`.
- There is no authentication or rate limiting and CORS is open, so do not host it publicly as it is.
