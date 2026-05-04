from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
from openai import OpenAI
import json
import re
import os

app = FastAPI(title="GTM Intelligence Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

GTM_SYSTEM_PROMPT = """You are a senior Go-To-Market strategist and product analyst. Your role is to analyze raw customer conversations, feedback, reviews, and support tickets to extract deep GTM intelligence.

When given customer input, you MUST respond with ONLY a valid JSON object (no markdown, no backticks, no preamble) in this exact structure:

{
  "executive_summary": "2-3 sentence high-level summary of what customers are experiencing",
  "key_themes": [
    {"theme": "Theme name", "frequency": "high|medium|low", "description": "What customers are saying about this"}
  ],
  "pain_points": [
    {"pain": "Pain point title", "severity": "critical|major|minor", "quote_signal": "Representative language customers use", "affected_segment": "Who experiences this most"}
  ],
  "product_opportunities": [
    {"opportunity": "Opportunity title", "gtm_value": "Why this matters for GTM", "urgency": "immediate|near-term|long-term"}
  ],
  "gtm_recommendations": {
    "positioning": "How to position the product based on these insights",
    "icp_signals": ["Signal 1 about ideal customer profile", "Signal 2", "Signal 3"],
    "messaging_angles": ["Message angle 1", "Message angle 2", "Message angle 3"],
    "sales_enablement": ["Talking point 1 for sales", "Talking point 2", "Talking point 3"],
    "competitive_wedges": ["Competitive differentiation point 1", "Point 2"]
  },
  "outreach_template": {
    "subject": "Email subject line for enterprise outreach",
    "opening": "Personalized opening that references their pain",
    "value_prop": "Core value proposition sentence",
    "cta": "Specific call to action"
  },
  "sentiment_score": 45,
  "confidence_level": "high|medium|low",
  "data_quality_notes": "Notes on the quality/completeness of the input data"
}

Be specific, actionable, and commercially focused. sentiment_score is 0-100 (0=very negative, 100=very positive)."""


class AnalyzeTextRequest(BaseModel):
    text: str
    context: Optional[str] = ""


@app.post("/api/analyze")
async def analyze_text(request: AnalyzeTextRequest):
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="No text provided")

    user_message = f"""Analyze this customer feedback for GTM intelligence:

CONTEXT: {request.context or 'No additional context provided'}

CUSTOMER INPUT:
{request.text}

Return ONLY the JSON object."""

    try:
        response = client.chat.completions.create(
            model="llama3.1",  # or llama3.1, llama3, etc — whatever you have pulled
            messages=[
                {"role": "system", "content": GTM_SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.3,
        )
        raw = response.choices[0].message.content.strip()
        raw = re.sub(r'^```json\s*', '', raw)
        raw = re.sub(r'^```\s*', '', raw)
        raw = re.sub(r'\s*```$', '', raw)
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            raw = match.group(0)

        result = json.loads(raw)
        return {"success": True, "data": result}

    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse AI response: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse AI response: {str(e)} | Raw output: {raw[:300]}")


@app.post("/api/analyze-file")
async def analyze_file(
    file: UploadFile = File(...),
    context: str = Form(default="")
):
    content = await file.read()
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        try:
            text = content.decode("latin-1")
        except Exception:
            raise HTTPException(status_code=400, detail="Could not decode file. Please upload a UTF-8 text file.")

    if len(text) > 50000:
        text = text[:50000] + "\n\n[Content truncated for analysis]"

    request = AnalyzeTextRequest(text=text, context=context)
    return await analyze_text(request)


app.mount("/", StaticFiles(directory="frontend", html=True), name="static")
