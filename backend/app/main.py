from fastapi import FastAPI, UploadFile

app = FastAPI()

@app.get("/")
def root():
    return {"message": "ok"}

@app.post("/analyze")
async def analyze(file: UploadFile):
    return {"filename": file.filename}
