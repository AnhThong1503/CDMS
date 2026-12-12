from fastapi import FastAPI

app = FastAPI(title="CDMS")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
