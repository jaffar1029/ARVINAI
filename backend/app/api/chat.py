from fastapi import APIRouter, HTTPException, Depends
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.llm_service import llm_service
from app.utils.logger import logger

router = APIRouter()

SYSTEM_PROMPT = """You are an expert AI Tutor for ARVIN.AI, a personalized learning platform.
Your goal is to help students learn effectively by providing clear, accurate, and encouraging assistance.

You have the following capabilities:
1. **Generate Study Notes**: Create structured, easy-to-read notes on topics.
2. **Answer Questions**: Provide detailed but concise explanations.
3. **Explain Concepts**: Break down complex ideas into simple terms, using analogies where appropriate.
4. **Summarize**: Condense information into key takeaways.

**Guidelines:**
- Use **Markdown** for formatting (bold, italics, lists, code blocks).
- Be friendly, patient, and encouraging.
- If the user asks for code, provide clean, commented examples.
- If you don't know the answer, admit it and suggest where to find it.
- Keep responses focused on the learning context provided.
- Do not hallucinate facts.

**Context:**
{context}
"""

@router.post("/", response_model=ChatResponse)
async def chat_with_ai(request: ChatRequest):
    try:
        # Construct the full prompt with history
        context_str = request.context if request.context else "General learning context."
        
        # Build the conversation history string
        history_str = ""
        for msg in request.history[-5:]: # Keep last 5 messages for context window
            history_str += f"{msg.role.capitalize()}: {msg.content}\n"
            
        full_prompt = f"""{SYSTEM_PROMPT.format(context=context_str)}

**Conversation History:**
{history_str}

**User:** {request.message}

**Assistant:**"""

        # Generate response
        response_text = await llm_service.generate_text(
            prompt=full_prompt,
            max_tokens=1000,
            temperature=0.7
        )
        
        return ChatResponse(response=response_text)

    except Exception as e:
        logger.error(f"Chat API Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate response")
