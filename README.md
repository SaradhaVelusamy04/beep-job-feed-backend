# BEEP Job Feed Backend

A lightweight Python & FastAPI backend that cleans, deduplicates, filters, and serves fresher-friendly job listings from `data/jobs.json`.

## Features

- **City normalization:** Maps common city aliases (e.g., `bangalore` -> `Bengaluru`, `gurgaon` -> `Gurugram`, `delhi` -> `New Delhi`, `navi mumbai` -> `Mumbai`) case-insensitively and title-cases other cities.
- **Experience parsing:** Extracts the minimum required years from experience strings (e.g., `"0-2 yrs"` -> `0`) and identifies fresher-friendly roles (`<= 1` year, `"Fresher"`, `"Internship"`).
- **Deduplication:** Removes duplicate job postings by comparing `company`, `title`, and `city` case-insensitively along with URLs stripped of tracking query parameters (`utm_*`, `ref`, `fbclid`, etc.).
- **Search & sorting:** Filters jobs by `city`, role keyword (`q`), and `fresher_only`, returning results sorted newest first by `posted_on`.

## Tech Stack

- Python 3
- FastAPI
- Uvicorn
- Pytest & HTTPX (for testing)

## Installation

```bash
python -m pip install -r requirements.txt
```

## Running Tests

```bash
python -m pytest -q
```

## Starting the FastAPI Server

```bash
uvicorn app:app --reload
```

The API will be available at `http://127.0.0.1:8000` (interactive docs at `http://127.0.0.1:8000/docs`).

## API Endpoints

### `GET /health`

Confirms the API service is running.

Example request:

```bash
curl http://127.0.0.1:8000/health
```

Example response:

```json
{"status": "ok"}
```

### `GET /jobs`

Returns filtered, deduplicated, and normalized job listings sorted newest first (`posted_on` descending).

Query parameters:

- `city` (optional, string): Filter by city name (case-insensitive, supports aliases like `Bangalore`).
- `q` (optional, string): Case-insensitive substring match against the job `title`.
- `fresher_only` (optional, boolean, default `true`): When `true`, returns only fresher-friendly jobs (`<= 1` year experience). Set to `false` to include experienced roles.

Example request:

```bash
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"
```
