from django.core.validators import MaxValueValidator, MinValueValidator, FileExtensionValidator
from django.db import models

from accounts.models import Profile
from experts.valdators import file_size_validator, validate_file_content
from experts.storage import ProofOfEducationCloudinaryStorage


# Create your models here.
class ExpertsListing(models.Model):
    profile = models.OneToOneField(Profile,on_delete=models.CASCADE)
    title = models.CharField(max_length=40)
    description = models.TextField(max_length=300)
    specialization = models.ManyToManyField("Specializations",related_name='specializations')
    experience_years = models.PositiveIntegerField(validators=[MaxValueValidator(50),MinValueValidator(1)])
    consultation_price = models.DecimalField(max_digits=5,decimal_places=2,validators=[MinValueValidator(1.00)])
    city = models.CharField(max_length=20)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    proof_of_education = models.FileField(
        storage=ProofOfEducationCloudinaryStorage(),
        validators=[
            FileExtensionValidator(['pdf', 'jpg', 'jpeg', 'png']),
            file_size_validator,
            validate_file_content
        ]
    )

class Specializations(models.Model):
    class CategoryChoices(models.TextChoices):
        RE = 'Real Estate','Real Estate'
        LA = 'Legal','Legal'
        PR = 'Programming', 'Programming'
    name = models.CharField(max_length=50,unique=True)
    category = models.CharField(max_length=12,choices=CategoryChoices.choices)
    description = models.TextField(max_length=200)

    def __str__(self):
        return self.name



