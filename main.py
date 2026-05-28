import uvicorn
from fastapi import FastAPI, Request
from worker import process_pr_review

app = FastAPI(title="AI Code Review Bot")
__myvar = "This was created to test the AI feedback"

@app.post("/webhook")
async def github_webhook(request: Request):
    # Parse the incoming json request from the payload
    payload = await request.json()
    print("====== Payload received from GitHub ======", payload)  # Log the entire payload for debugging

    # Check if the webhook event contains the pull request data
    if "pull_request" in payload:
        action = payload.get("action")
        pr_url = payload["pull_request"].get("html_url")
        pr_title = payload["pull_request"].get("title")

        # Only trigger the review if the PR is newly opened or synchronized (updated)
        if action in ["opened", "synchronize"]:
            print(f"🚀 FASTAPI: Received PR '{pr_title}'. Delegating to background worker...")
            
            # .delay() is the magic Celery method that runs this in the background
            process_pr_review.delay(pr_title, pr_url)
        
    return {"status": "success", "message": "Webhook received"}


if __name__ == "__main__":
    # Runs the server on port 8000 with auto-reload enabled
    uvicorn.run("main:app", host = "0.0.0.0", port = 8000, reload = True)
