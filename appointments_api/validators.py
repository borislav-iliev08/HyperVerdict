from django.core.exceptions import ValidationError
import magic


def file_size_validator(value):
    max_size = 20 * 1024 * 1024
    if value.size > max_size:
        raise ValidationError(f'File size cannot exceed {max_size//(1024*1024)} MB.')
    return value

def validate_file_content(value):
    allowed_mime_types = {'application/pdf','image/jpeg','image/png',}

    mime_type = magic.from_buffer(value.read(2048), mime=True)
    value.seek(0)

    if mime_type not in allowed_mime_types:
        raise ValidationError('Invalid file content. Only PDF, JPG, JPEG and PNG files are allowed.')
    return value
