from typing import List
from app.models.documents import Document, Message, make_document
from .db import convex_client


def listDocumentsByIds(documentIds: List[str]) -> List[Document]:
    documents = convex_client.query(
        "documents:listDocumentsByIds", {"documentIds": documentIds}
    )
    return make_document(documents)


def save_message(message: Message):
    convex_client.mutation(
        "documents:createMessage",
        {
            "chatId": "kd70afszeedkprn3hxn4zbe79n7q30v5",
            "content": message.content,
            "type": message.type,
            "usage_metadata": message.usage_metadata.model_dump(),
        },
    )
