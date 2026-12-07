from cloudinary_storage.storage import MediaCloudinaryStorage
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

# Create your models here.

class ProfileUserManager(BaseUserManager):
    def _create_user(self, email,password, **extra_fields):
        if not email:
            raise ValueError("The given email must be set")


        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email,  password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self._create_user(email, password, **extra_fields)



class ProfileBaseUser(AbstractBaseUser,PermissionsMixin):
    class RoleChoice(models.TextChoices):
        CL = 'Customer','Customer'
        EX='Professional','Professional'
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name','last_name']
    email = models.EmailField(unique=True,blank=False,null=False)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    role = models.CharField(max_length=15,choices=RoleChoice.choices,default=RoleChoice.CL)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    objects = ProfileUserManager()

    def __str__(self):
        return self.email


class Profile(models.Model):
    user = models.OneToOneField(ProfileBaseUser,on_delete=models.CASCADE,primary_key=True)
    age = models.PositiveIntegerField(blank=True,null=True,validators=[MaxValueValidator(110),MinValueValidator(18)])
    phone_number = models.CharField(max_length=20,blank=True,null=True,unique=True)
    profile_picture = models.ImageField(
        upload_to='accounts/',
        storage=MediaCloudinaryStorage(),
        null=True,
        blank=True
    )
    bio = models.TextField(blank=True,null=True,max_length=300)
    city = models.CharField(max_length=20,blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


