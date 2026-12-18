from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Optional
from pathlib import Path
from .config import APP_ORIGIN, STORAGE_DIR
from .database import init_db, save_project, list_projects, get_project
from .agents import generate_comic
from .services import generate_image
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from fastapi.responses import FileResponse
import json

app = FastAPI(title="ComicCraft AI API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[APP_ORIGIN, "http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.mount("/storage", StaticFiles(directory=str(STORAGE_DIR)), name="storage")

@app.on_event("startup")
def startup(): init_db()

class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=5, max_length=2000)
    genre: str = "Adventure"
    language: str = "English"
    scene_count: int = Field(default=4, ge=2, le=8)
    art_style: str = "cinematic comic book"

class SaveRequest(BaseModel):
    project: dict
    project_id: Optional[int] = None

@app.get("/")
def root(): return {"name":"ComicCraft AI API","docs":"/docs","status":"running"}

@app.get("/api/health")
def health(): return {"status":"ok"}

@app.post("/api/generate")
def generate(req: GenerateRequest):
    try:
        result = generate_comic(req.model_dump())
        return result
    except Exception as e:
        raise HTTPException(502, f"Story generation failed: {e}")

@app.post("/api/panels/{scene_id}/generate")
def panel_generate(scene_id: str, body: dict):
    try:
        url = generate_image(body.get("prompt","comic panel illustration"))
        return {"scene_id":scene_id, "image_url":url}
    except Exception as e:
        raise HTTPException(502, str(e))

@app.post("/api/projects")
def create_or_update(req: SaveRequest):
    try:
        pid = save_project(req.project, req.project_id)
        return {"id":pid, "message":"Project saved"}
    except Exception as e: raise HTTPException(500, str(e))

@app.get("/api/projects")
def projects(): return list_projects()

@app.get("/api/projects/{pid}")
def project(pid: int):
    item = get_project(pid)
    if not item: raise HTTPException(404,"Project not found")
    return item

@app.get("/api/projects/{pid}/pdf")
def export_pdf(pid: int):
    item = get_project(pid)
    if not item: raise HTTPException(404,"Project not found")
    data = item["data"]
    out = STORAGE_DIR / f"comic-{pid}.pdf"
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42)
    story = [Paragraph(data.get("title","ComicCraft AI Comic"), styles["Title"]), Spacer(1,12),
             Paragraph(data.get("story",{}).get("synopsis",""), styles["BodyText"]), Spacer(1,18)]
    for scene in data.get("scenes",[]):
        story.append(Paragraph(f"Panel {scene.get('id','')}: {scene.get('title','')}", styles["Heading2"]))
        img = scene.get("image_url","")
        if img.startswith("/storage/images/"):
            p = STORAGE_DIR / "images" / Path(img).name
            if p.exists():
                story.append(RLImage(str(p), width=4.8*inch, height=3.0*inch, kind="proportional"))
        story.append(Paragraph(scene.get("description",""), styles["BodyText"]))
        for line in scene.get("dialogue",[]):
            story.append(Paragraph(f"<b>{line.get('speaker','')}</b>: {line.get('text','')}", styles["BodyText"]))
        story.append(Spacer(1,14))
    doc.build(story)
    return FileResponse(out, media_type="application/pdf", filename=f"comiccraft-{pid}.pdf")
