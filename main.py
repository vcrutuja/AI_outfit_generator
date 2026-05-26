from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from ai_service import generate_image
import shutil
import os
import uuid
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# -----------------------------
# CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# FOLDERS
# -----------------------------
os.makedirs("uploads/outfits", exist_ok=True)
os.makedirs("uploads/references", exist_ok=True)
os.makedirs("outputs/generated", exist_ok=True)

# -----------------------------
# STATIC FILES
# -----------------------------
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

# -----------------------------
# HOME
# -----------------------------
@app.get("/")
def home():
    return {"message": "AI Outfit Generator Running"}

# -----------------------------
# PROMPT ENGINE
# -----------------------------
def build_prompt(outfit_path, reference_path):
    return """
Ultra realistic ecommerce fashion photoshoot.

The model is wearing EXACT same outfit as reference outfit image:
- same fabric
- same texture
- same color
- same stitching
- same logo
- same pattern

Only change:
- model identity
- pose
- lighting
- background
- camera angle

High-end fashion catalog image, studio lighting, 8k detail, sharp focus.
"""

# -----------------------------
# UPLOAD API
# -----------------------------
@app.post("/upload/")
async def upload_images(
    outfit: UploadFile = File(...),
    reference: UploadFile = File(...)
):

    # Save outfit
    outfit_path = f"uploads/outfits/{uuid.uuid4()}_{outfit.filename}"
    with open(outfit_path, "wb") as buffer:
        shutil.copyfileobj(outfit.file, buffer)

    # Save reference
    reference_path = f"uploads/references/{uuid.uuid4()}_{reference.filename}"
    with open(reference_path, "wb") as buffer:
        shutil.copyfileobj(reference.file, buffer)

    # AI PIPELINE (ONLY CALL AI SERVICE)
    prompt = build_prompt(outfit_path, reference_path)
    generated_url = generate_image(prompt, outfit_path, reference_path)

    return {
        "message": "Images processed successfully",
        "outfit_url": f"http://127.0.0.1:8000/{outfit_path}",
        "reference_url": f"http://127.0.0.1:8000/{reference_path}",
        "generated_url": generated_url
    }
@app.post("/upload-batch/")
async def upload_batch(
    outfits: list[UploadFile] = File(...),
    reference: UploadFile = File(...)
):

    results = []

    # Save reference image
    reference_path = f"uploads/references/{uuid.uuid4()}_{reference.filename}"

    with open(reference_path, "wb") as buffer:
        shutil.copyfileobj(reference.file, buffer)

    # Process each outfit
    for outfit in outfits:

        outfit_path = f"uploads/outfits/{uuid.uuid4()}_{outfit.filename}"

        with open(outfit_path, "wb") as buffer:
            shutil.copyfileobj(outfit.file, buffer)

        prompt = build_prompt(outfit_path, reference_path)

        generated_url = generate_image(
            prompt,
            outfit_path,
            reference_path
        )

        results.append({
            "generated_url": generated_url
        })

    return {
        "results": results
    }