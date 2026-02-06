from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Optional
from datetime import datetime
import uvicorn

from detector import ScamDetector
from persona import PersonaAgent
from extractor import EntityExtractor
from ethics import EthicsGuard

app = FastAPI(title="Agentic Honeypot AI", version="1.0.0")

# In-memory state
conversation_state: Dict[str, dict] = {}

# Initialize components
scam_detector = ScamDetector()
persona_agent = PersonaAgent()
entity_extractor = EntityExtractor()
ethics_guard = EthicsGuard()


class MessageRequest(BaseModel):
    conversation_id: str
    incoming_message: str
    timestamp: str


class ExtractedEntities(BaseModel):
    upi_id: Optional[str] = None
    bank_account: Optional[str] = None
    phone_number: Optional[str] = None
    url: Optional[str] = None


class MessageResponse(BaseModel):
    is_scam: bool
    confidence_score: float
    persona_state: str
    extracted_entities: ExtractedEntities
    conversation_reply: str
    stop_reason: Optional[str] = None


@app.post("/process-message", response_model=MessageResponse)
async def process_message(request: MessageRequest):
    """
    Main endpoint to process incoming messages, detect scams,
    extract entities, and generate appropriate responses.
    """
    conversation_id = request.conversation_id
    incoming_message = request.incoming_message
    
    # Initialize or retrieve conversation state
    if conversation_id not in conversation_state:
        conversation_state[conversation_id] = {
            "turn_count": 0,
            "history": [],
            "persona_state": "normal",
            "extracted_data": {
                "upi_id": None,
                "bank_account": None,
                "phone_number": None,
                "url": None
            },
            "stopped": False
        }
    
    state = conversation_state[conversation_id]
    
    # Check if conversation is already stopped
    if state["stopped"]:
        return MessageResponse(
            is_scam=True,
            confidence_score=1.0,
            persona_state="stopped",
            extracted_entities=ExtractedEntities(**state["extracted_data"]),
            conversation_reply="",
            stop_reason=state.get("stop_reason", "Conversation already stopped")
        )
    
    # Increment turn count
    state["turn_count"] += 1
    state["history"].append({
        "role": "scammer",
        "message": incoming_message,
        "timestamp": request.timestamp
    })
    
    # Step 1: Scam Detection
    scam_result = scam_detector.analyze(incoming_message, state["history"])
    is_scam = scam_result["is_scam"]
    confidence_score = scam_result["confidence_score"]
    
    # Step 2: Entity Extraction
    entities = entity_extractor.extract(incoming_message)
    
    # Update extracted data (merge with existing)
    for key, value in entities.items():
        if value and not state["extracted_data"][key]:
            state["extracted_data"][key] = value
    
    # Step 3: Ethics Check
    ethics_check = ethics_guard.check(
        incoming_message=incoming_message,
        turn_count=state["turn_count"],
        extracted_data=state["extracted_data"],
        conversation_history=state["history"]
    )
    
    if ethics_check["should_stop"]:
        state["stopped"] = True
        state["stop_reason"] = ethics_check["reason"]
        state["persona_state"] = "stopped"
        
        return MessageResponse(
            is_scam=is_scam,
            confidence_score=confidence_score,
            persona_state="stopped",
            extracted_entities=ExtractedEntities(**state["extracted_data"]),
            conversation_reply="",
            stop_reason=ethics_check["reason"]
        )
    
    # Step 4: Generate Persona Response
    if is_scam and confidence_score >= 0.6:
        state["persona_state"] = "naive_bait"
        reply = persona_agent.generate_response(
            incoming_message=incoming_message,
            conversation_history=state["history"],
            extracted_data=state["extracted_data"],
            scam_indicators=scam_result.get("indicators", [])
        )
    else:
        state["persona_state"] = "normal"
        reply = "I'm not sure I understand. Could you clarify?"
    
    # Add bot response to history
    state["history"].append({
        "role": "bot",
        "message": reply,
        "timestamp": datetime.utcnow().isoformat()
    })
    
    return MessageResponse(
        is_scam=is_scam,
        confidence_score=confidence_score,
        persona_state=state["persona_state"],
        extracted_entities=ExtractedEntities(**state["extracted_data"]),
        conversation_reply=reply,
        stop_reason=None
    )


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Agentic Honeypot AI"}


@app.get("/conversation/{conversation_id}")
async def get_conversation_state(conversation_id: str):
    """Get the current state of a conversation (for debugging)"""
    if conversation_id not in conversation_state:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conversation_state[conversation_id]


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
