"""
LexGuard V3 - Chat Router
AI-powered conversational interface for contract queries.
"""

from fastapi import APIRouter, HTTPException
from models.schemas import ChatRequest, ChatResponse, ErrorResponse
from services.llm_client import get_llm_client

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
async def chat_with_contract(request: ChatRequest):
    """Chat about a contract using AI."""
    try:
        llm = get_llm_client()
        if llm is None:
            # Fallback: rule-based responses
            reply = _rule_based_chat_reply(request.message)
            return ChatResponse(success=True, reply=reply)

        # Build prompt with conversation history
        history_str = ""
        for msg in request.conversation_history:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_str += f"{role}: {content}\n"

        prompt = f"""You are LexGuard, an AI legal assistant specialized in Indian contract law.
Help the user understand contract clauses, risks, and legal implications in simple language.

Conversation history:
{history_str}

User: {request.message}

Provide a clear, helpful response in simple language suitable for non-lawyers."""

        result = llm.generate(prompt)
        reply = result if isinstance(result, str) else str(result)

        return ChatResponse(
            success=True,
            reply=reply,
            suggestions=[
                "What are the biggest risks in this contract?",
                "Can you explain the termination clause?",
                "What should I negotiate?",
            ],
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def _rule_based_chat_reply(message: str) -> str:
    """Simple rule-based fallback when LLM is not available."""
    msg_lower = message.lower()

    if "risk" in msg_lower:
        return (
            "Based on the contract analysis, key risks include: clauses with "
            "unlimited liability, one-sided termination rights, and vague dispute "
            "resolution terms. I recommend negotiating these before signing."
        )
    elif "terminate" in msg_lower or "termination" in msg_lower:
        return (
            "The termination clause defines how and when either party can end the "
            "contract. Look for: notice period requirements, termination fees, and "
            "whether termination is mutual or one-sided."
        )
    elif "negotiat" in msg_lower:
        return (
            "Key areas to negotiate: 1) Limit liability to contract value, "
            "2) Add mutual termination rights, 3) Specify governing law as Indian law, "
            "4) Include dispute resolution via arbitration in India."
        )
    elif "indian law" in msg_lower or "bharatiya" in msg_lower:
        return (
            "This contract is governed by Indian law. Key statutes that may apply: "
            "Indian Contract Act 1872, Consumer Protection Act 2019, and if applicable, "
            "IT Act 2000 for digital agreements."
        )
    else:
        return (
            "I'm LexGuard, your AI legal assistant. I can help you understand contract "
            "risks, explain complex clauses in simple language, and suggest negotiation "
            "points. What specific clause or concern would you like to discuss?"
        )