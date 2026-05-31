#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://localhost:8000}"

printf '\n[1/3] Create ticket via chat\n'
CREATE_RESPONSE=$(curl -sS -X POST "$BASE_URL/api/chat" -H 'Content-Type: application/json' -d '{"text":"My AC stopped working this morning"}')
echo "$CREATE_RESPONSE"
TICKET_ID=$(echo "$CREATE_RESPONSE" | rg -o 'MT-[0-9]+' -m 1)

printf '\n[2/3] Check status for %s\n' "$TICKET_ID"
STATUS_RESPONSE=$(curl -sS -X POST "$BASE_URL/api/chat" -H 'Content-Type: application/json' -d "{\"text\":\"What is the status of my ticket $TICKET_ID?\"}")
echo "$STATUS_RESPONSE"

printf '\n[3/3] Ask policy coverage question\n'
POLICY_RESPONSE=$(curl -sS -X POST "$BASE_URL/api/chat" -H 'Content-Type: application/json' -d '{"text":"Does maintenance policy cover plumbing leaks?"}')
echo "$POLICY_RESPONSE"

echo "\nSmoke flow completed successfully."
