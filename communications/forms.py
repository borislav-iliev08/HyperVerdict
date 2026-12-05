from django import forms

from communications.models import Message


class MessageCreateForm(forms.ModelForm):
    class Meta:
        model = Message
        fields=['content']

        widgets = {
            'content': forms.Textarea(attrs={'rows': 3,'placeholder': 'Write your message...'}),
        }


class MessageEditForm(MessageCreateForm):
    ...

