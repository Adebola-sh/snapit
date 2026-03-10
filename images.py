from dotenv import load_dotenv
from imagekitio import ImageKit
import os

load_dotenv()

priv_key = os.getenv("IMAGEKIT_PRIVATE_KEY")

# ImageKit v5 SDK — only private_key is needed for server-side operations
imagekit = ImageKit(
    private_key=priv_key,
)
