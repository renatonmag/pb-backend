import os
from dotenv import load_dotenv

from convex import ConvexClient

load_dotenv(".env.local")
CONVEX_URL = os.getenv("CONVEX_URL")

convex_client = ConvexClient(CONVEX_URL)
