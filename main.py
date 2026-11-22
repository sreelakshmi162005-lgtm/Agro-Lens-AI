from fastapi import FastAPI, UploadFile, File, HTTPException
from PIL import Image
import io
import sqlite3

from database import create_database

app = FastAPI(title="Agro-Lens-AI")

create_database()


@app.get("/")
def home():
    return {
        "message": "Agro-Lens-AI Backend is running!"
    }


@app.post("/api/predict")
async def predict(file: UploadFile = File(...)):

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Please upload an image"
        )

    try:
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes))
        image.verify()

        connection = sqlite3.connect("smart_farming.db")
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO scan_history
            (filename, prediction, confidence)
            VALUES (?, ?, ?)
            """,
            (file.filename, "Pending CNN model", 0.0)
        )

        connection.commit()
        connection.close()

        return {
            "filename": file.filename,
            "message": "Image uploaded and saved successfully!",
            "prediction": "CNN model connection pending"
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Backend error:", error)
        raise HTTPException(
            status_code=400,
            detail="Invalid image file or database error"
    )


@app.get("/api/history")
def history():

    connection = sqlite3.connect("smart_farming.db")
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM scan_history ORDER BY id DESC"
    )

    records = cursor.fetchall()
    connection.close()

    return {
        "history": [dict(record) for record in records]
    }

