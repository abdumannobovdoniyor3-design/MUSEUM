import os, json, uuid, sqlite3
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv

load_dotenv()
ROOT = Path(__file__).parent
UPLOADS = ROOT / "uploads"
UPLOADS.mkdir(exist_ok=True)
DB = ROOT / "museum.db"
app = FastAPI(title="MUSEUM API")

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS museums (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, recipient TEXT NOT NULL,
            theme TEXT NOT NULL, message TEXT NOT NULL, character TEXT NOT NULL,
            media TEXT NOT NULL, created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )''')
init_db()

@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.post("/api/museums")
async def create_museum(
    title: str = Form(...),
    recipient: str = Form(...),
    theme: str = Form(...),
    message: str = Form(...),
    character: str = Form(...),
    media: list[UploadFile] = File(default=[])
):
    museum_id = uuid.uuid4().hex[:10]
    saved = []
    for item in media[:8]:
        if not item.filename:
            continue
        suffix = Path(item.filename).suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".webm"}:
            continue
        data = await item.read()
        if len(data) > 25 * 1024 * 1024:
            continue
        name = f"{museum_id}_{uuid.uuid4().hex[:8]}{suffix}"
        (UPLOADS / name).write_bytes(data)
        kind = "video" if suffix in {".mp4", ".webm"} else "image"
        saved.append({"url": f"/uploads/{name}", "kind": kind, "name": item.filename})
    with db() as con:
        con.execute(
            "INSERT INTO museums(id,title,recipient,theme,message,character,media) VALUES(?,?,?,?,?,?,?)",
            (museum_id, title[:100], recipient[:40], theme[:30], message[:2000], character[:20], json.dumps(saved))
        )
    return {"id": museum_id, "url": f"/m/{museum_id}"}

@app.get("/api/museums/{museum_id}")
def get_museum(museum_id: str):
    with db() as con:
        row = con.execute("SELECT * FROM museums WHERE id=?", (museum_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Muzey topilmadi")
    result = dict(row)
    result["media"] = json.loads(result["media"])
    return result

@app.get("/m/{museum_id}")
def museum_page(museum_id: str):
    return FileResponse(ROOT / "static" / "index.html")

app.mount("/uploads", StaticFiles(directory=UPLOADS), name="uploads")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
