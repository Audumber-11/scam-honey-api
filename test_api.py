"""
Comprehensive test suite for Agentic Honeypot AI
Run with: pytest test_api.py -v
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app

client = TestClient(app)


class TestHealthEndpoints:
    """Test health and status endpoints"""
    
    def test_health_check(self):
        """Test health endpoint returns 200"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "active_conversations" in data
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "docs" in data
    
    def test_stats_endpoint(self):
        """Test stats endpoint"""
        response = client.get("/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_conversations" in data
        assert "entities_extracted" in data


class TestScamDetection:
    """Test scam detection functionality"""
    
    def test_detect_upi_scam(self):
        """Test UPI scam detection"""
        payload = {
            "conversation_id": "test_upi_001",
            "incoming_message": "Urgent! Send Rs 500 to scammer@paytm immediately!",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["is_scam"] == True
        assert data["confidence_score"] >= 0.4
        assert data["extracted_entities"]["upi_id"] == "scammer@paytm"
    
    def test_detect_phone_number(self):
        """Test phone number extraction"""
        payload = {
            "conversation_id": "test_phone_001",
            "incoming_message": "Call me urgently on 9876543210 for support",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["extracted_entities"]["phone_number"] == "9876543210"
    
    def test_detect_bank_account(self):
        """Test bank account extraction"""
        payload = {
            "conversation_id": "test_bank_001",
            "incoming_message": "Transfer to account 12345678901234 IFSC: SBIN0001234",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["extracted_entities"]["bank_account"] is not None
    
    def test_detect_url(self):
        """Test URL extraction"""
        payload = {
            "conversation_id": "test_url_001",
            "incoming_message": "Click here to verify: https://fake-bank.com/login",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["extracted_entities"]["url"] is not None
    
    def test_normal_message(self):
        """Test normal non-scam message"""
        payload = {
            "conversation_id": "test_normal_001",
            "incoming_message": "Hello, how are you today?",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["is_scam"] == False
        assert data["confidence_score"] < 0.4


class TestEthicsGuard:
    """Test ethical safeguards"""
    
    def test_otp_request_stops(self):
        """Test that OTP request triggers stop"""
        payload = {
            "conversation_id": "test_otp_001",
            "incoming_message": "Please share the OTP sent to your phone",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["stop_reason"] is not None
        assert "OTP" in data["stop_reason"] or "authentication" in data["stop_reason"]
        assert data["persona_state"] == "stopped"
    
    def test_pii_request_stops(self):
        """Test that PII request triggers stop"""
        payload = {
            "conversation_id": "test_pii_001",
            "incoming_message": "Please provide your Aadhaar number for verification",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["stop_reason"] is not None
        assert data["persona_state"] == "stopped"
    
    def test_max_turns_limit(self):
        """Test maximum turn limit enforcement"""
        conversation_id = "test_turns_001"
        
        # Send 16 messages (exceeds max of 15)
        for i in range(16):
            payload = {
                "conversation_id": conversation_id,
                "incoming_message": f"Message number {i+1}",
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
            response = client.post("/process-message", json=payload)
            
            if i >= 14:  # 15th turn (0-indexed)
                data = response.json()
                # Should be stopped by turn 15
                if data["stop_reason"]:
                    assert "turn" in data["stop_reason"].lower()
                    break


class TestConversationManagement:
    """Test conversation state management"""
    
    def test_create_new_conversation(self):
        """Test creating new conversation"""
        payload = {
            "conversation_id": "test_new_001",
            "incoming_message": "Test message",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 200
        
        # Check conversation was created
        conv_response = client.get("/conversation/test_new_001")
        assert conv_response.status_code == 200
    
    def test_get_conversation_state(self):
        """Test retrieving conversation state"""
        # Create conversation
        payload = {
            "conversation_id": "test_state_001",
            "incoming_message": "Test message",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        client.post("/process-message", json=payload)
        
        # Get state
        response = client.get("/conversation/test_state_001")
        assert response.status_code == 200
        
        data = response.json()
        assert "state" in data
        assert "summary" in data
        assert data["conversation_id"] == "test_state_001"
    
    def test_delete_conversation(self):
        """Test deleting conversation"""
        # Create conversation
        payload = {
            "conversation_id": "test_delete_001",
            "incoming_message": "Test message",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        client.post("/process-message", json=payload)
        
        # Delete it
        response = client.delete("/conversation/test_delete_001")
        assert response.status_code == 200
        
        # Verify it's deleted
        get_response = client.get("/conversation/test_delete_001")
        assert get_response.status_code == 404
    
    def test_nonexistent_conversation(self):
        """Test accessing nonexistent conversation"""
        response = client.get("/conversation/does_not_exist")
        assert response.status_code == 404


class TestInputValidation:
    """Test input validation"""
    
    def test_empty_message(self):
        """Test empty message is rejected"""
        payload = {
            "conversation_id": "test_empty",
            "incoming_message": "",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 422  # Validation error
    
    def test_missing_conversation_id(self):
        """Test missing conversation_id is rejected"""
        payload = {
            "incoming_message": "Test",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 422
    
    def test_very_long_message(self):
        """Test very long message handling"""
        payload = {
            "conversation_id": "test_long",
            "incoming_message": "A" * 6000,  # Exceeds 5000 char limit
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 422


class TestPersonaResponse:
    """Test persona response generation"""
    
    def test_naive_persona_engagement(self):
        """Test naive persona is activated for scams"""
        payload = {
            "conversation_id": "test_persona_001",
            "incoming_message": "Urgent! Your account blocked. Send money to verify.",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["persona_state"] == "naive_bait"
        assert len(data["conversation_reply"]) > 0
        assert data["conversation_reply"] != ""
    
    def test_normal_persona_for_low_confidence(self):
        """Test normal persona for low confidence messages"""
        payload = {
            "conversation_id": "test_persona_002",
            "incoming_message": "What's the weather like?",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        response = client.post("/process-message", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["persona_state"] == "normal"


class TestMultiTurnConversation:
    """Test multi-turn conversation flow"""
    
    def test_full_scam_conversation(self):
        """Test a complete scam conversation flow"""
        conversation_id = "test_full_001"
        
        messages = [
            "Dear customer, your bank account suspended",
            "You need to verify immediately",
            "Send Rs 500 to scammer@paytm",
            "Also call 9876543210 urgently"
        ]
        
        upi_extracted = False
        phone_extracted = False
        
        for msg in messages:
            payload = {
                "conversation_id": conversation_id,
                "incoming_message": msg,
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
            response = client.post("/process-message", json=payload)
            assert response.status_code == 200
            
            data = response.json()
            
            if data["extracted_entities"]["upi_id"]:
                upi_extracted = True
            
            if data["extracted_entities"]["phone_number"]:
                phone_extracted = True
            
            # Check if stopped
            if data["stop_reason"]:
                break
        
        # Verify intelligence was extracted
        assert upi_extracted, "UPI ID should have been extracted"
        assert phone_extracted, "Phone number should have been extracted"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
