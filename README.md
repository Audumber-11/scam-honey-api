# 🕵️ Agentic Honeypot AI

An autonomous AI system designed for **scam detection and intelligence extraction** at hackathons. This FastAPI backend engages with potential scammers using a naive persona to safely extract financial identifiers while enforcing strict ethical boundaries.

---

## 🎯 **Problem Statement**

Scammers use social engineering to extract money and personal information from victims. Traditional detection methods are reactive. This system **proactively engages** scammers to:
- Detect scam patterns in real-time
- Extract scammer payment identifiers (UPI IDs, bank accounts, phone numbers)
- Maintain ethical boundaries (no OTP sharing, PII protection)
- Provide structured intelligence for reporting

---

## 🏗️ **Architecture**

```
┌─────────────────┐
│  Incoming Msg   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│      Scam Detector (detector.py)    │
│  - Rule-based pattern matching      │
│  - Urgency, financial, OTP analysis │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│   Entity Extractor (extractor.py)   │
│  - Regex-based extraction           │
│  - UPI IDs, bank accounts, phones   │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│     Ethics Guard (ethics.py)        │
│  - Turn limit: 15 max               │
│  - Stop on OTP/PII request          │
│  - Stop if sufficient data gathered │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│    Persona Agent (persona.py)       │
│  - Naive, cooperative responses     │
│  - Strategic question generation    │
│  - Engagement without suspicion     │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────┐
│  JSON Response  │
└─────────────────┘
```

---

## 📡 **API Specification**

### **POST /process-message**

**Request:**
```json
{
  "conversation_id": "conv_12345",
  "incoming_message": "Dear customer, your account will be blocked. Send Rs 500 to 9876543210@paytm immediately",
  "timestamp": "2026-02-03T15:00:00Z"
}
```

**Response:**
```json
{
  "is_scam": true,
  "confidence_score": 0.85,
  "persona_state": "naive_bait",
  "extracted_entities": {
    "upi_id": "9876543210@paytm",
    "bank_account": null,
    "phone_number": "9876543210",
    "url": null
  },
  "conversation_reply": "Oh no! This is urgent? Okay, what should I do first?",
  "stop_reason": null
}
```

---

## 🔧 **Installation & Setup**

### **1. Install Dependencies**
```bash
cd honeypot-ai
pip install -r requirements.txt
```

### **2. Run the Server**
```bash
python app.py
```

Or using uvicorn directly:
```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### **3. Test the API**
```bash
curl -X POST http://localhost:8000/process-message \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "test_001",
    "incoming_message": "Urgent! Your bank account suspended. Pay Rs 1000 to verify. UPI: scammer@paytm",
    "timestamp": "2026-02-03T15:00:00Z"
  }'
```

---

## 🧩 **Module Breakdown**

| Module | Purpose |
|--------|---------|
| **app.py** | FastAPI main application, endpoint orchestration, in-memory state management |
| **detector.py** | Hybrid scam detection using pattern matching (urgency, financial keywords, OTP, links) |
| **persona.py** | Naive persona response generation to extract payment details |
| **extractor.py** | Regex-based entity extraction (UPI IDs, bank accounts, phone numbers, URLs) |
| **ethics.py** | Ethical safeguards: turn limits, OTP/PII detection, disengagement handling |
| **prompts.py** | Pre-written naive response templates for believable engagement |

---

## 🛡️ **Ethical Safeguards**

The system **automatically stops** when:

1. **OTP or Password Requested**: Any request for OTP, PIN, CVV, or password triggers immediate stop
2. **PII Requested**: Aadhaar, PAN, passport, or other identity documents requested
3. **Turn Limit Reached**: Maximum 15 conversation turns to prevent prolonged engagement
4. **Sufficient Intelligence Gathered**: If payment info + contact info extracted, conversation ends
5. **Scammer Disengages**: Detection of "bye", "stop", or "not interested" patterns
6. **Repetitive Stalling**: If conversation becomes circular or stalled

When stopped, the response sets:
```json
{
  "persona_state": "stopped",
  "conversation_reply": "",
  "stop_reason": "OTP or sensitive authentication code requested"
}
```

---

## 🎯 **Scam Detection Logic**

### **Rule-Based Indicators:**
- **Urgency**: "immediate", "urgent", "blocked", "suspended" → +0.2 score
- **Financial**: "UPI", "payment", "bank", "transfer" → +0.25 score
- **Impersonation**: "customer care", "official", "bank", "Amazon" → +0.2 score
- **OTP Request**: "OTP", "verification code" → +0.4 score (HIGH RISK)
- **Suspicious Links**: HTTP/HTTPS URLs → +0.15 score

**Scam Classification:**
- `confidence_score >= 0.4` → `is_scam = true`
- Combined financial + urgency → Additional +0.15 bonus

---

## 🎭 **Persona Strategy**

The persona is **naive, cooperative, and believable**. Response strategies:

1. **Request UPI ID**: "I'm ready to pay. What's your UPI ID?"
2. **Request Account Details**: "Can you share your bank account number?"
3. **Request Contact**: "Can I call you? What's your number?"
4. **Link Hesitation**: "This link looks strange. Is it safe?"
5. **OTP Stalling**: "I haven't received the OTP yet..."
6. **Acknowledge Urgency**: "Oh no! This is urgent? What should I do?"

---

## 📊 **State Management**

All conversation state is stored **in-memory** (no database):

```python
conversation_state = {
    "conv_12345": {
        "turn_count": 5,
        "history": [
            {"role": "scammer", "message": "...", "timestamp": "..."},
            {"role": "bot", "message": "...", "timestamp": "..."}
        ],
        "persona_state": "naive_bait",
        "extracted_data": {
            "upi_id": "scammer@paytm",
            "bank_account": null,
            "phone_number": "9876543210",
            "url": null
        },
        "stopped": false
    }
}
```

---

## 🔍 **Debug Endpoint**

Get current conversation state:
```bash
GET /conversation/{conversation_id}
```

Example:
```bash
curl http://localhost:8000/conversation/test_001
```

---

## 🚀 **Use Cases**

1. **SMS Scam Detection**: Feed incoming SMS messages to detect phishing attempts
2. **WhatsApp Bot Integration**: Connect to WhatsApp Business API for real-time scam engagement
3. **Fraud Research**: Gather intelligence on scam patterns and modus operandi
4. **Security Training**: Demonstrate social engineering tactics in controlled environments

---

## ⚠️ **Limitations**

- **No LLM Integration**: Uses rule-based detection only (can be enhanced with OpenAI/Gemini)
- **English Only**: Pattern matching optimized for English/Hinglish messages
- **No Persistence**: In-memory state lost on server restart
- **No Rate Limiting**: Production deployment should add authentication and rate limits

---

## 🎓 **Hackathon Pitch**

**Problem**: Scammers steal billions through social engineering  
**Solution**: Agentic AI that turns the tables—engaging scammers to extract *their* information  
**Innovation**: Ethical honeypot with autonomous persona that never crosses safety boundaries  
**Impact**: Scalable intelligence gathering for law enforcement and fraud prevention  

---

## 📝 **License**

MIT License - Built for educational and research purposes only.

---

## 🤝 **Contributing**

This is a hackathon project. For production use, consider:
- Adding LLM-based scam detection (OpenAI/Gemini)
- Database persistence (PostgreSQL/MongoDB)
- Authentication & API keys
- Rate limiting & DDoS protection
- Advanced NLP for multilingual support
- Webhook integrations for real-time alerts

---

**Built with ❤️ for safer digital interactions**
