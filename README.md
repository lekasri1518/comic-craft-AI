# ComicCraft AI

An AI comic-production starter built with React + Tailwind, FastAPI, LangGraph, Gemini, Cloudflare Workers AI (FLUX.1 Schnell), SQLite, local image storage, and ReportLab.

## Features
- Story generation with title, synopsis, chapters, scenes and alternative endings.
- Character generation with reusable visual descriptions.
- Multi-agent LangGraph workflow (story, character, scene, dialogue, art direction, layout, quality).
- Comic panel image generation through Cloudflare Workers AI.
- SQLite project persistence, panel regeneration, editable dialogue, PDF export.
- API-key-free demo mode for story/character generation; image generation and Gemini require credentials.

## Requirements
- Python 3.10+
- Node.js 20+
- Gemini API key: https://aistudio.google.com/app/apikey
- Cloudflare account, Account ID and API token with Workers AI access.

## Backend setup (Windows PowerShell)
```powershell
cd ComicCraftAI\backend
py -3.11 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `backend\.env` and add your keys. Start the API:
```powershell
python -m uvicorn app.main:app --reload
```
API docs: http://localhost:8000/docs

If PowerShell blocks activation, use Command Prompt:
```cmd
.venv\Scripts\activate.bat
```

## Frontend setup (open a second terminal)
```powershell
cd ComicCraftAI\frontend
npm install
Copy-Item .env.example .env
npm run dev
```
Open the Vite URL shown (normally http://localhost:5173).

## API configuration
`backend/.env`:
- `GEMINI_API_KEY`: required for Gemini story generation; without it the app uses a local demo response.
- `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`: required for FLUX.1 Schnell image generation.
- `CLOUDFLARE_IMAGE_MODEL`: defaults to `@cf/black-forest-labs/flux-1-schnell`.

Do not commit `.env` or share API keys. `.env.example` is safe to commit.

## How to use
1. Open ComicCraft AI and select **Create story**.
2. Enter an idea, choose genre, language, number of scenes and art style.
3. Generate the story. The backend runs the LangGraph workflow and returns structured scenes.
4. Generate panels. Each scene prompt is sent to Cloudflare FLUX.1 Schnell; generated files are stored in `backend/storage/images`.
5. Edit dialogue directly in the workspace. Changes are saved to SQLite.
6. Export the project as a PDF.

## Notes
- The project intentionally starts with SQLite for a simple local implementation.
- Images are stored on the backend's local disk; the browser receives `/storage/...` URLs.
- If image generation is not configured, the API returns a clear error and the UI keeps the story editable.
- This is a final-year project starter, not a hosted multi-user SaaS deployment. Add authentication, rate limiting, cloud object storage and deployment secrets before public launch.
