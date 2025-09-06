from pprint import pprint
from typing import List
from fastapi import APIRouter
from pydantic import BaseModel, Field

import asyncio
from app.db.documents import listDocumentsByIds, save_message
from app.query_server.query_server import (
    XMLDocument,
    query_llm,
)
from app.models.documents import Message, UsageMetadata, make_document
from app.utils.config import API_TIMEOUT
import logging
from app.db.db import convex_client

logger = logging.getLogger(__name__)

qa_router = APIRouter(
    prefix="/qa",
    tags=["question answering"],
)


class QuestionAnsweringRequest(BaseModel):
    question: str = Field(..., description="question to be answered")
    document_ids: List[str] = Field(
        ..., description="document ids to be answered"
    )


class QuestionAnsweringResponse(BaseModel):
    data: str = Field(..., description="answer to the question")


@qa_router.post(
    "/query",
    description="ask questions related to documents.",
)
async def answer_question(req: QuestionAnsweringRequest):
    query_text = req.question
    document_ids = req.document_ids

    documents = listDocumentsByIds(document_ids)

    xml_document = XMLDocument(documents[0])
    xml_document.prepare()
    answer = await query_llm(query_text, xml_document.text)

    save_message(answer)
    return answer
