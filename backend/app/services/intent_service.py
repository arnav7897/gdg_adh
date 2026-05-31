from __future__ import annotations

import re

from app.models import IntentResponse, IntentType


TICKET_ID_RE = re.compile(r"\bMT-\d+\b", re.IGNORECASE)


class IntentService:
    def detect(self, text: str) -> IntentResponse:
        normalized = text.lower().strip()
        ticket_id = self.extract_ticket_id(text)

        status_keywords = {"status", "update", "track", "where", "assigned", "technician", "eta"}
        policy_keywords = {"policy", "cover", "covered", "maintenance policy", "eligible", "leak"}
        create_keywords = {
            "not working",
            "stopped",
            "broken",
            "issue",
            "problem",
            "leak",
            "failed",
            "repair",
            "fix",
            "ac",
        }
        faq_keywords = {"how do", "how to", "what is", "when", "can i", "faq"}

        if ticket_id and any(word in normalized for word in status_keywords):
            return IntentResponse(intent=IntentType.CHECK_STATUS, confidence=0.97, extracted_ticket_id=ticket_id)

        if "ticket" in normalized and any(word in normalized for word in status_keywords):
            return IntentResponse(intent=IntentType.CHECK_STATUS, confidence=0.9, extracted_ticket_id=ticket_id)

        if any(word in normalized for word in policy_keywords):
            return IntentResponse(intent=IntentType.POLICY_QUESTION, confidence=0.9)

        if any(word in normalized for word in create_keywords):
            return IntentResponse(intent=IntentType.CREATE_TICKET, confidence=0.92)

        if any(word in normalized for word in faq_keywords):
            return IntentResponse(intent=IntentType.GENERAL_FAQ, confidence=0.7)

        return IntentResponse(intent=IntentType.GENERAL_FAQ, confidence=0.45)

    @staticmethod
    def extract_ticket_id(text: str) -> str | None:
        match = TICKET_ID_RE.search(text)
        if not match:
            return None
        return match.group(0).upper()
