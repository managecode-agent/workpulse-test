import uuid
from typing import Tuple

from django.conf import settings
from supabase import create_client, Client


def get_supabase_client() -> Client:
    if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
        raise RuntimeError("Supabase is not configured. Set SUPABASE_URL and SUPABASE_KEY.")
    return create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)


def upload_to_supabase(file_bytes: bytes, filename: str, content_type: str | None = None) -> Tuple[str, str]:
    """
    Upload bytes to Supabase Storage and return (bucket, path).
    """
    supabase = get_supabase_client()
    bucket = settings.SUPABASE_BUCKET
    unique_name = f"{uuid.uuid4()}_{filename}"
    path = unique_name
    file_options = {"content-type": content_type} if content_type else None
    supabase.storage.from_(bucket).upload(path=path, file=file_bytes, file_options=file_options)
    return bucket, path


