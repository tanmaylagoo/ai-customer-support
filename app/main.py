from fastapi import FastAPI

app = FastAPI(title="AI Customer Support", description="An AI-powered customer support application.", version="1.0.0")

@app.get("/health")
def health_check()->dict:
    return {"status":"healthy", "message":"The AI Customer Support application is running smoothly."} 
