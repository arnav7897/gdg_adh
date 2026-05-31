"use client";

import { useMemo, useState } from "react";

type ConversationTurn = {
  role: "tenant" | "assistant";
  text: string;
};

type AppState = "idle" | "listening" | "processing" | "speaking" | "error";

type ChatResponse = {
  intent: string;
  response_text: string;
  needs_clarification: boolean;
};

type SpeechRecognitionConstructor = new () => SpeechRecognition;

declare global {
  interface Window {
    webkitSpeechRecognition?: SpeechRecognitionConstructor;
    SpeechRecognition?: SpeechRecognitionConstructor;
  }
}

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";

export default function HomePage() {
  const [conversation, setConversation] = useState<ConversationTurn[]>([
    {
      role: "assistant",
      text: "Welcome. Tell me your issue, ask a ticket status, or ask what maintenance policy covers.",
    },
  ]);
  const [state, setState] = useState<AppState>("idle");
  const [lastError, setLastError] = useState<string>("");

  const speechRecognition = useMemo(() => {
    if (typeof window === "undefined") {
      return null;
    }
    return window.SpeechRecognition ?? window.webkitSpeechRecognition ?? null;
  }, []);

  const statusLabel = useMemo(() => {
    switch (state) {
      case "listening":
        return "Listening";
      case "processing":
        return "Processing";
      case "speaking":
        return "Speaking";
      case "error":
        return "Error";
      default:
        return "Ready";
    }
  }, [state]);

  const addTurn = (turn: ConversationTurn) => {
    setConversation((prev) => [...prev, turn]);
  };

  const speak = (text: string) => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) {
      return;
    }

    setState("speaking");
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1;
    utterance.pitch = 1;
    utterance.onend = () => setState("idle");
    utterance.onerror = () => setState("error");
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
  };

  const sendToAssistant = async (text: string) => {
    setState("processing");
    setLastError("");
    addTurn({ role: "tenant", text });

    try {
      const response = await fetch(`${API_BASE}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });

      if (!response.ok) {
        throw new Error(`Backend returned ${response.status}`);
      }

      const payload = (await response.json()) as ChatResponse;
      addTurn({ role: "assistant", text: payload.response_text });
      speak(payload.response_text);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Unable to contact backend";
      setLastError(message);
      setState("error");
      addTurn({
        role: "assistant",
        text: "I hit a temporary issue while reaching the backend. Please try again.",
      });
    }
  };

  const startListening = () => {
    if (!speechRecognition) {
      setState("error");
      setLastError("Speech recognition is not supported in this browser.");
      return;
    }

    setState("listening");
    setLastError("");

    const recognition = new speechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onresult = async (event) => {
      const text = event.results[0][0].transcript;
      await sendToAssistant(text);
    };

    recognition.onerror = () => {
      setState("error");
      setLastError("Speech recognition failed. Try again or use text input.");
    };

    recognition.onend = () => {
      setState((previous) => (previous === "listening" ? "idle" : previous));
    };

    recognition.start();
  };

  return (
    <main className="app-shell">
      <section className="panel">
        <header className="panel-header">
          <p className="eyebrow">Tenant Support</p>
          <h1>Voice-First Property Assistant</h1>
          <span className={`status-chip status-${state}`}>{statusLabel}</span>
        </header>

        <div className="conversation" aria-live="polite">
          {conversation.map((turn, index) => (
            <article key={`${turn.role}-${index}`} className={`bubble bubble-${turn.role}`}>
              <p className="role-label">{turn.role === "tenant" ? "Tenant" : "Assistant"}</p>
              <p>{turn.text}</p>
            </article>
          ))}
        </div>

        <footer className="panel-footer">
          <button type="button" className="primary-button" onClick={startListening}>
            Start Voice Input
          </button>
          <button
            type="button"
            className="secondary-button"
            onClick={() => sendToAssistant("Does maintenance policy cover plumbing leaks?")}
          >
            Run Policy Demo Prompt
          </button>
        </footer>

        {lastError ? <p className="error-text">{lastError}</p> : null}
      </section>
    </main>
  );
}
