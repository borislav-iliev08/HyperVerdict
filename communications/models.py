from django.db import models

from accounts.models import Profile


# Create your models here.
class Conversation(models.Model):
    client = models.ForeignKey(Profile,on_delete=models.CASCADE,related_name='client_conversation')
    expert = models.ForeignKey(Profile,on_delete=models.CASCADE,related_name='expert_conversation')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Message(models.Model):
    conversation = models.ForeignKey(Conversation,on_delete=models.CASCADE)
    sender = models.ForeignKey(Profile,on_delete=models.CASCADE)
    content = models.TextField(max_length=150)
    is_read = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
