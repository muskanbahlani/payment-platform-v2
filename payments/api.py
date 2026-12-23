from fastapi import FastAPI

app = FastAPI(title="Payment Platform V2")


@app.get("/health")
def health():
    return {"status": "ok"}
