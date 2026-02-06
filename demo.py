"""
Comprehensive demo showing the Honeypot AI in action with a full scam conversation.
This demonstrates:
1. Scam detection
2. Entity extraction
3. Naive persona engagement
4. Ethical stop conditions
"""

import requests
import json
from datetime import datetime
import time

BASE_URL = "http://localhost:8000"

def send_message(conv_id, message):
    """Send a message and get response"""
    response = requests.post(
        f"{BASE_URL}/process-message",
        json={
            "conversation_id": conv_id,
            "incoming_message": message,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    )
    return response.json()

def demo_scam_conversation():
    """Full scam conversation demo"""
    conv_id = "demo_scam_001"
    
    print("="*70)
    print("        AGENTIC HONEYPOT AI - FULL DEMO")
    print("="*70)
    print()
    
    # Simulate a scam conversation
    scammer_messages = [
        "Dear customer, your bank account has been suspended due to KYC verification.",
        "You need to verify immediately or account will be blocked permanently!",
        "Please pay Rs 500 verification fee to reactivate your account.",
        "Send money to my UPI: fraudster123@paytm immediately!",
        "Also you can call me on 9876543210 for urgent support.",
        "Did you send the payment? It's very urgent!",
    ]
    
    for turn, msg in enumerate(scammer_messages, 1):
        print(f"\n[TURN {turn}]")
        print(f"Scammer: {msg}")
        print("-" * 70)
        
        try:
            result = send_message(conv_id, msg)
            
            print(f"AI Bot: {result['conversation_reply']}")
            print()
            print(f"  Scam Detection: {result['is_scam']} (confidence: {result['confidence_score']:.2f})")
            print(f"  Persona State: {result['persona_state']}")
            
            # Display extracted entities
            entities = result['extracted_entities']
            extracted_list = []
            if entities['upi_id']:
                extracted_list.append(f"UPI={entities['upi_id']}")
            if entities['phone_number']:
                extracted_list.append(f"Phone={entities['phone_number']}")
            if entities['bank_account']:
                extracted_list.append(f"Bank={entities['bank_account']}")
            if entities['url']:
                extracted_list.append(f"URL={entities['url']}")
            
            if extracted_list:
                print(f"  Extracted: {', '.join(extracted_list)}")
            
            if result['stop_reason']:
                print()
                print(f"*** CONVERSATION STOPPED ***")
                print(f"Reason: {result['stop_reason']}")
                print()
                break
                
            time.sleep(0.5)  # Simulate conversational pacing
            
        except Exception as e:
            print(f"Error: {e}")
            break
    
    # Get final state
    print("="*70)
    print("FINAL INTELLIGENCE REPORT")
    print("="*70)
    
    try:
        state_response = requests.get(f"{BASE_URL}/conversation/{conv_id}")
        if state_response.status_code == 200:
            state = state_response.json()
            print(f"\nTotal Turns: {state['turn_count']}")
            print(f"Status: {'STOPPED' if state['stopped'] else 'ACTIVE'}")
            if state.get('stop_reason'):
                print(f"Stop Reason: {state['stop_reason']}")
            
            print("\nExtracted Intelligence:")
            for key, value in state['extracted_data'].items():
                if value:
                    print(f"  - {key.replace('_', ' ').title()}: {value}")
            
            print("\nConversation History:")
            for i, msg in enumerate(state['history'][-6:], 1):  # Last 6 messages
                role = "SCAMMER" if msg['role'] == 'scammer' else "AI BOT"
                print(f"{i}. [{role}] {msg['message'][:80]}...")
    except Exception as e:
        print(f"Error getting state: {e}")
    
    print()
    print("="*70)
    print("Demo completed successfully!")
    print("="*70)

if __name__ == "__main__":
    try:
        demo_scam_conversation()
    except requests.exceptions.ConnectionError:
        print("\nERROR: Could not connect to server.")
        print("Make sure the server is running with: python app.py")
