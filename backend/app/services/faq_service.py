from __future__ import annotations


def answer_faq(question: str) -> str:
    q = question.lower()

    if "report" in q and "issue" in q:
        return "You can report an issue by describing it here using voice or text, and I will create a maintenance ticket."

    if "track" in q or "status" in q:
        return "You can track your ticket by saying: what is the status of ticket MT-101?"

    if "how long" in q or "maintenance" in q:
        return "Most maintenance requests are handled within 24-48 hours depending on urgency and technician availability."

    return "I can help create tickets, check ticket status, and answer maintenance policy questions."
