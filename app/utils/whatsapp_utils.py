import os
from fastapi import Request, Form
from twilio.twiml.messaging_response import MessagingResponse
from app.services.whatsapp_service import whatsapp_service
from app.services.voice_service import voice_service
import httpx

async def handle_whatsapp_webhook(request: Request):
    form_data = await request.form()
    incoming_msg = form_data.get('Body', '').strip()
    sender_number = form_data.get('From', '')
    media_url = form_data.get('MediaUrl0', None)
    
    # Initialize Twilio response
    response = MessagingResponse()
    
    # Handle Voice Messages
    if media_url:
        # 1. Download audio file
        # 2. Transcribe via voice_service
        # 3. Process as text
        # (Simplified for Phase 5 demo)
        incoming_msg = "[Voice Message Transcribed]" 
        
    # Process Message via CAPE Logic
    reply_text = await whatsapp_service.handle_message(sender_number, incoming_msg)
    
    # Split response if too long for WhatsApp (1600 chars limit)
    if len(reply_text) > 1500:
        response.message(reply_text[:1500])
        response.message(reply_text[1500:])
    else:
        response.message(reply_text)
    
    return str(response)
