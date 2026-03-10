from fastapi import FastAPI, HTTPException, File, UploadFile, Form, Depends
from contextlib import asynccontextmanager
from .db import Post, create_db, get_async_session
from .schemas import PostResponse, PostUpdate
from images import imagekit
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db()
    yield

app = FastAPI(title="Snapit API", lifespan=lifespan)


@app.get("/")
def home():
    return {"message": "Welcome to Snapit 📸"}


@app.post("/upload", response_model=PostResponse, status_code=201)
async def create_post(
    file: UploadFile = File(...),
    caption: str = Form(""),
    session: AsyncSession = Depends(get_async_session),
):
    """Upload an image to ImageKit and create a new post."""

    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Only images are allowed. Got: {file.content_type}",
        )

    # Read file contents
    contents = await file.read()
    original_name = file.filename or "untitled"
    file_stem = original_name.rsplit(".", 1)[0]

    # Upload to ImageKit
    try:
        result = imagekit.files.upload(
            file=contents,
            file_name=original_name,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"ImageKit upload failed: {str(e)}")

    # Creating my post record with ImageKit URL added
    post = Post(
        caption=caption,
        image_url=result.url,
        imagekit_file_id=result.file_id,
        media_type=file.content_type,
        file_name=file_stem,
    )
    session.add(post)
    await session.commit()
    await session.refresh(post)
    return post


@app.get("/posts", response_model=List[PostResponse])
async def get_feed(session: AsyncSession = Depends(get_async_session)):
    """Get all posts, newest first."""
    results = await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts = results.scalars().all()

    if not posts:
        raise HTTPException(status_code=404, detail="No posts found")
    return posts


@app.get("/posts/{post_id}", response_model=PostResponse)
async def get_post(post_id: str, session: AsyncSession = Depends(get_async_session)):
    """Get a single post by ID."""
    post = await session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


@app.put("/posts/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: str,
    update: PostUpdate,
    session: AsyncSession = Depends(get_async_session),
):
    """Update a post's caption."""
    post = await session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    if update.caption is not None:
        post.caption = update.caption

    await session.commit()
    await session.refresh(post)
    return post


@app.delete("/posts/{post_id}", status_code=204)
async def delete_post(post_id: str, session: AsyncSession = Depends(get_async_session)):
    """Delete a post and its image from ImageKit."""
    post = await session.get(Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Delete image from ImageKit if we have a file ID
    if post.imagekit_file_id:
        try:
            imagekit.files.delete(file_id=post.imagekit_file_id)
        except Exception:
            pass

    await session.delete(post)
    await session.commit()
    return None
