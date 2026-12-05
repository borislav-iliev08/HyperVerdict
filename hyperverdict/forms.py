from django import forms


class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'autocomplete': 'name', 'placeholder': 'Your name'}),
    )
    email = forms.EmailField(
        max_length=254,
        widget=forms.EmailInput(attrs={'autocomplete': 'email', 'placeholder': 'you@example.com'}),
    )
    subject = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'What would you like to discuss?'}),
    )
    message = forms.CharField(
        max_length=3000,
        widget=forms.Textarea(attrs={'rows': 6, 'placeholder': 'Write your message...'}),
    )
