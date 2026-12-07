from cloudinary_storage.storage import RawMediaCloudinaryStorage
from django.core.validators import FileExtensionValidator
from django.db import models
from accounts.models import Profile
from appointments_api.validators import validate_file_content, file_size_validator
from experts.models import ExpertsListing


# Create your models here.
class Appointment(models.Model):
    class StatusChoice(models.TextChoices):
        PE = 'Pending','Pending',
        C = 'Confirmed','Confirmed'
        RE = 'Rejected','Rejected'
        CA = 'Cancelled','Cancelled'
        CO = 'Completed','Completed'

    client = models.ForeignKey(Profile,on_delete=models.CASCADE,related_name='appointments_api')
    expert_listing = models.ForeignKey(ExpertsListing,on_delete=models.SET_NULL,null=True,related_name='appointments_api')
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    status = models.CharField(max_length=16,choices=StatusChoice.choices,default=StatusChoice.PE)
    subject = models.CharField(max_length=50)
    description = models.TextField(max_length=200)
    document = models.FileField(
        storage=RawMediaCloudinaryStorage(),
        validators=[
            FileExtensionValidator(['pdf', 'jpg', 'jpeg', 'png']),
            file_size_validator,
            validate_file_content
        ]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

