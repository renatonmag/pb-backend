from enum import Enum
import json
import logging
import os

from dotenv import load_dotenv
from app.models.documents import Document, Message, UsageMetadata
from langchain.chat_models import init_chat_model
from langchain_core.prompts import PromptTemplate

load_dotenv(".env.local")


llm = init_chat_model(
    "gemini-2.5-flash", model_provider="google_genai", temperature=0.0
)

prompt_template = PromptTemplate.from_template(
    """
You are a day trader mentor. Your task is to answer questions about day trading.
You need to answer the question based on the context.
For each answer, provide the relevant gallery photos (galleryId) in JSON format.
Do not include markdown.
If the gallery is not mentioned in the context, answer only with the textual information.
If the context provided is not suficient say: Eu não posso responder sua pergunta.
Output format:
[{{
  "text": "Your textual answer here.",
  "galleryId": <the relevant gallery photo ID or null>
}},{{
  "text": "Your textual answer here.",
  "galleryId": <the relevant gallery photo ID or null>
}},{{
  "text": "Your textual answer here.",
  "galleryId": <the relevant gallery photo ID or null>
}},]

Context information is below.
---------------------
{context_str}
---------------------
Given the context information and not prior knowledge, answer the query.
Query: {query_str}
Answer: 
"""
)

logger = logging.getLogger(__name__)


class Source(str, Enum):
    GEMINI_2_5_FLASH = "gemini-2.5-flash"


class XMLDocument:
    def __init__(self, document: Document):
        self.document = document
        self.last_block_kind = None
        self.text = None

    def prepare(self):
        text = "<document>\n"
        text += f"<title>{self.document.title}</title>\n"
        number = 1
        gallery = None

        for block in self.document.blocks:
            if block.gallery_id is not None:
                gallery = f'<gallery id="{block.gallery_id}"/>'

            if block.kind == "text":
                if gallery is not None:
                    text += f"<p><text>{block.content}</text> {gallery}</p>\n"
                    gallery = None
                else:
                    text += " " + block.content + "\n"
            elif block.kind == "ol":
                if self.last_block_kind != "ol":
                    number = 1
                else:
                    number += 1

                formated = f"{number}. {block.content}"
                if gallery is not None:
                    text += f"<p><text>{formated}</text> {gallery}</p>\n"
                    gallery = None
                else:
                    text += " " + formated + "\n"
            elif block.kind == "ul":
                formated = f"- {block.content}"

                if gallery is not None:
                    text += f"<p><text>{formated}</text> {gallery}</p>\n"
                    gallery = None
                else:
                    text += " " + formated + "\n"

            self.last_block_kind = block.kind
        text += "</document>"
        self.text = text


# class QueryEngine:
#     def __init__(self):
#         self._current_model = Source.GEMINI_2_5_FLASH
#         self._index = None


async def query_llm(question: str, context: str):
    messages = prompt_template.invoke(
        {"query_str": question, "context_str": context}
    )
    response = await llm.ainvoke(messages)
    return Message(
        content=response.content,
        type="ai",
        usage_metadata=UsageMetadata(
            input_tokens=response.usage_metadata["input_tokens"],
            output_tokens=response.usage_metadata["output_tokens"],
            total_tokens=response.usage_metadata["total_tokens"],
        ),
    )
