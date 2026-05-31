from __future__ import annotations

from app.models import ChatRequest, ChatResponse, CreateTicketRequest, IntentType
from app.services.faq_service import answer_faq
from app.services.intent_service import IntentService
from app.services.rag_service import RagService
from app.services.sentiment_service import SentimentService
from app.services.ticket_service import TicketService


class ChatService:
    def __init__(
        self,
        intent_service: IntentService,
        ticket_service: TicketService,
        rag_service: RagService,
        sentiment_service: SentimentService,
    ) -> None:
        self.intent_service = intent_service
        self.ticket_service = ticket_service
        self.rag_service = rag_service
        self.sentiment_service = sentiment_service

    def handle(self, payload: ChatRequest) -> ChatResponse:
        intent = self.intent_service.detect(payload.text)

        if intent.intent == IntentType.CREATE_TICKET:
            sentiment = self.sentiment_service.detect(payload.text)
            priority = "High" if sentiment.is_frustrated else "Normal"
            ticket = self.ticket_service.create_ticket(
                CreateTicketRequest(issue=payload.text, tenant=payload.tenant, priority=priority)
            )
            escalation = " I marked this as high priority because your message sounds urgent." if sentiment.is_frustrated else ""
            return ChatResponse(
                intent=IntentType.CREATE_TICKET,
                response_text=f"Your maintenance request has been created. Ticket ID {ticket.id}.{escalation}",
                ticket=ticket,
            )

        if intent.intent == IntentType.CHECK_STATUS:
            ticket_id = intent.extracted_ticket_id or self.intent_service.extract_ticket_id(payload.text)
            if not ticket_id:
                return ChatResponse(
                    intent=IntentType.CHECK_STATUS,
                    response_text="Please share your ticket ID in the format MT-101 so I can check its status.",
                    needs_clarification=True,
                )

            ticket = self.ticket_service.get_ticket(ticket_id)
            if ticket is None:
                return ChatResponse(
                    intent=IntentType.CHECK_STATUS,
                    response_text=f"I could not find ticket {ticket_id}. Please verify the ID and try again.",
                    needs_clarification=True,
                )

            technician_text = (
                f"assigned to technician {ticket.technician}" if ticket.technician else "pending technician assignment"
            )
            eta_text = f"Expected visit {ticket.eta}." if ticket.eta else "ETA will be shared shortly."
            return ChatResponse(
                intent=IntentType.CHECK_STATUS,
                response_text=f"Ticket {ticket.id} is {ticket.status.value}, {technician_text}. {eta_text}",
                ticket=ticket,
            )

        if intent.intent == IntentType.POLICY_QUESTION:
            answer, sources = self.rag_service.answer(payload.text)
            return ChatResponse(
                intent=IntentType.POLICY_QUESTION,
                response_text=answer,
                sources=sources,
            )

        return ChatResponse(
            intent=IntentType.GENERAL_FAQ,
            response_text=answer_faq(payload.text),
            needs_clarification=intent.confidence < 0.55,
        )
