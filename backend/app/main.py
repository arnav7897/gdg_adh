from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.models import (
    ChatRequest,
    ChatResponse,
    CreateTicketRequest,
    IntentRequest,
    IntentResponse,
    QARequest,
    QAResponse,
    TicketRecord,
)
from app.services.chat_service import ChatService
from app.services.intent_service import IntentService
from app.services.rag_service import RagService
from app.services.sentiment_service import SentimentService
from app.services.ticket_service import TicketService


class Container:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.intent_service = IntentService()
        self.sentiment_service = SentimentService()
        self.ticket_service = TicketService(
            sqlite_path=settings.sqlite_path,
            seed_path=settings.data_dir / "tickets.json",
        )
        self.rag_service = RagService(settings.data_dir, settings.vector_dir)
        self.chat_service = ChatService(
            intent_service=self.intent_service,
            ticket_service=self.ticket_service,
            rag_service=self.rag_service,
            sentiment_service=self.sentiment_service,
        )


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    container = Container(settings)

    app = FastAPI(title="Voice-First Property Assistant", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    def get_container() -> Container:
        return container

    @app.get("/health")
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/intent", response_model=IntentResponse)
    def detect_intent(payload: IntentRequest, c: Container = Depends(get_container)) -> IntentResponse:
        return c.intent_service.detect(payload.text)

    @app.post("/api/tickets", response_model=TicketRecord)
    def create_ticket(payload: CreateTicketRequest, c: Container = Depends(get_container)) -> TicketRecord:
        return c.ticket_service.create_ticket(payload)

    @app.get("/api/tickets/{ticket_id}", response_model=TicketRecord)
    def get_ticket(ticket_id: str, c: Container = Depends(get_container)) -> TicketRecord:
        ticket = c.ticket_service.get_ticket(ticket_id)
        if ticket is None:
            raise HTTPException(status_code=404, detail="Ticket not found")
        return ticket

    @app.post("/api/qa", response_model=QAResponse)
    def answer_question(payload: QARequest, c: Container = Depends(get_container)) -> QAResponse:
        answer, sources = c.rag_service.answer(payload.question)
        return QAResponse(answer=answer, sources=sources)

    @app.post("/api/chat", response_model=ChatResponse)
    def chat(payload: ChatRequest, c: Container = Depends(get_container)) -> ChatResponse:
        return c.chat_service.handle(payload)

    return app


app = create_app()
