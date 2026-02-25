from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import os
import uuid
from redis import Redis
from rq import Queue
from rq import get_current_job

from database import create_job, update_job_result, get_job, get_recent_jobs

from crewai import Crew, Process
from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from task import analyze_financial_document, verification, risk_assessment, investment_analysis

app = FastAPI(title="Financial Document Analyzer")


redis_conn = Redis.from_url(os.getenv('REDIS_URL', 'redis://localhost:6379'))
q = Queue(connection=redis_conn)

def run_crew(query: str, file_path: str="data/sample.pdf"):
    """To run the whole crew"""
    job = get_current_job()
    job_id = job.get_id() if job else None
    
    try:
        financial_crew = Crew(
            agents=[verifier, financial_analyst, risk_assessor, investment_advisor],
            tasks=[verification, analyze_financial_document, risk_assessment, investment_analysis],
            process=Process.sequential,
            verbose=True,
            max_rpm=10
        )
        
        result = financial_crew.kickoff({'query': query, 'path': file_path})
        res_data = result.json_dict if hasattr(result, 'json_dict') else str(result)
        
        if job_id:
            update_job_result(job_id, res_data, "finished")
        return res_data
        
    except Exception as e:
        if job_id:
            update_job_result(job_id, {"error": str(e)}, "failed")
        import traceback
        traceback.print_exc()
        raise e

@app.get("/")
async def root():
    return {"message": "Financial Document Analyzer API is running"}

@app.post("/analyze")
async def analyze_document(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights")
):
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"
    
    try:
        os.makedirs("data", exist_ok=True)
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        if not query:
            query = "Analyze this financial document for investment insights"
            
        job_id = str(uuid.uuid4())
        user_id = "anonymous_user" 
        create_job(job_id, user_id, file.filename, query.strip())
        
        job = q.enqueue(run_crew, query=query.strip(), file_path=file_path, job_id=job_id, job_timeout='1h')
        
        return {
            "status": "queued",
            "job_id": job.get_id(),
            "query": query,
            "message": "Analysis started in background. Use /status/{job_id} to check progress."
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error queuing job: {str(e)}")


@app.get("/status/{job_id}")
async def get_status(job_id: str):
    """Check the status of a queued analysis job."""
    try:
        db_job = get_job(job_id)
        if not db_job:
            
            rq_job = q.fetch_job(job_id)
            if not rq_job:
                raise HTTPException(status_code=404, detail="Job not found")
            return {"status": rq_job.get_status()}
            
        return {
            "status": db_job["status"],
            "filename": db_job["filename"],
            "query": db_job["query"],
            "result": db_job["result"],
            "created_at": db_job["created_at"],
            "updated_at": db_job["updated_at"]
        }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/jobs")
async def list_jobs():
    """Retrieve the 10 most recent jobs from the database."""
    try:
        return {"jobs": get_recent_jobs(10)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)