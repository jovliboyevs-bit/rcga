import uuid


def generate_upload_path(instance, filename):
    """
    Fayllarni tartibli papkalarda saqlash uchun.
    Misol: publications/2024/abc123.pdf
    """
    ext = filename.split('.')[-1]
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    model_name = instance.__class__.__name__.lower()
    return f"{model_name}s/{unique_name}"


def get_multilingual_field(data: dict, lang: str = 'en') -> str:
    """
    JSONB maydondan kerakli tilni olish.
    Agar til topilmasa, 'en' tilida qaytaradi.
    """
    if isinstance(data, dict):
        return data.get(lang) or data.get('en', '')
    return str(data) if data else ''
