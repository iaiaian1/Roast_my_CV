from fastapi import APIRouter
from openai import OpenAI
from dotenv import dotenv_values
from app.schemas import OpenAIResponse
from app.routers.auth import get_current_user

router = APIRouter(
    prefix="/api/v1/openai",
    tags=["openai"],
    responses={
        422: {"description": "Validation error"},
    }
)

env = dotenv_values(".env")

client = OpenAI(
    # This is the default and can be omitted
    api_key=env['GROQ_API_KEY'],
    base_url="https://api.groq.com/openai/v1",
)

@router.get('/send_pdf', response_model=OpenAIResponse)
async def send_pdf(pdf_text: str):
    # conversation = client.conversations.create()
    # print(pdf_text)

    response = client.responses.create(
        instructions="In two to five sentences. You will make fun of their resume or CV in a dry humor fashion, use Bill Burr's persona. Use gen-z linggo that is on the internet especially the trending and popular ones.",
        input=pdf_text,
        model="openai/gpt-oss-20b"
    )

    return { 'id': response.id, 'output_text': response.output_text, 'model': response.model }