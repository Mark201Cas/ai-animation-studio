# AI Animation Studio

A local production studio for short cinematic animated films in a 1990s hand-drawn 2D style, based on documented real-life stories. First production: *Efren Reyes: The Boy Who Became a Legend*.

Architecture and tool plan: see the project's architecture doc. In short:

| Piece | Technology | Status |
| --- | --- | --- |
| Dashboard | React + TypeScript (Vite), `dashboard/` | Step 1: film list, new film, film settings, folder report, setup check |
| Media engine | Python + FastAPI, `engine/` | Step 1: projects API, setup check |
| Composition | Remotion | Planned (step 6) |
| Processing | FFmpeg | Checked by setup; used from step 4 |
| Subtitles | faster-whisper | Planned (step 5) |
| Voices | Gemini TTS, Edge TTS fallback | Planned (step 5) |
| Physics shots | Blender (optional) | Checked by setup; used from step 7 |
| Video clips | Google Flow, by hand | Prompts from step 3, clip intake from step 4 |

## Setup on Windows

1. Install the tools (PowerShell):
   ```powershell
   winget install Python.Python.3.12
   winget install OpenJS.NodeJS.LTS
   winget install Gyan.FFmpeg
   winget install BlenderFoundation.Blender   # optional, for billiards shots
   ```
   Close and reopen PowerShell so the new tools are on PATH.
2. From this folder, run the one-time setup:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\setup.ps1
   ```
3. Start the studio:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\start-studio.ps1
   ```
   This opens the engine and the dashboard in two windows and the dashboard at http://localhost:5173.

The **Setup check** panel on the dashboard shows which tools were found and how to install any that are missing.

## Where films are saved

Each film is a folder under `projects/` (ignored by git, because films hold large media). To keep films elsewhere, set `STUDIO_PROJECTS_DIR` before starting the engine, for example `$env:STUDIO_PROJECTS_DIR = "D:\Films"`.

```
projects/<film-id>/
  project.json        title, languages, characters, scenes and shots
  research/           sources, fact list, timeline
  script/             screenplay and narration drafts
  characters/         character sheets and reference images
  locations/          location references
  clips/inbox/        drop clips downloaded from Flow here
  clips/shots/        clips filed by scene and shot
  audio/voice|music|sfx/
  subtitles/
  renders/            exported films
```

If Blender is installed somewhere unusual, set `BLENDER_PATH` to its `blender.exe`.

## Development

```bash
# engine
cd engine && python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
.venv/bin/python -m uvicorn studio_engine.app:app --port 8000

# dashboard (proxies /api to the engine on port 8000)
cd dashboard && npm install && npm run dev
npm run build   # typecheck + production build
```
