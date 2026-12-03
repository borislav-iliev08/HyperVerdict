from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from accounts.models import Profile
from experts.models import ExpertsListing


# Create your models here.
class Review(models.Model):
    title = models.CharField(max_length=50,unique=True)
    content = models.TextField(max_length=250)
    author = models.ForeignKey(Profile,on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(validators=[MaxValueValidator(6),MinValueValidator(0)])
    experts_listing = models.ForeignKey(ExpertsListing,on_delete=models.CASCADE,related_name='reviews')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_flagged = models.BooleanField(default=False,editable=False)
