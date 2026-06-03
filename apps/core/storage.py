from storages.backends.s3boto3 import S3Boto3Storage


class MediaStorage(S3Boto3Storage):
    """
    S3 yoki MinIO uchun custom storage.
    Fayllar 'media/' papkasida saqlanadi.
    """
    location = 'media'
    file_overwrite = False
