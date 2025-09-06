from fastapi.middleware.cors import CORSMiddleware
from app.db.db import convex_client
from app.routes.qa_router import qa_router as qa_router_v1

from fastapi import FastAPI


# print(
#     convex_client.query(
#         "documents:listDocumentsByIds",
#         {"documentIds": ["jh7dtrvd3934j4xcmdpm67j8q97pg89z"]},
#     )
# )

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(qa_router_v1)
