from django import forms
from django.core.exceptions import ValidationError

from hyperverdict.mixins import DisabledFormMixin
from reviews.models import Review


class ReviewBaseForm(forms.ModelForm):
    class Meta:
        model = Review
        exclude=['author','is_flagged','experts_listing']

        widgets={
             'title':forms.TextInput(attrs={'placeholder':'Give a name on your review'}),
             'content':forms.Textarea(attrs={'rows':5,'placeholder':'Share your thoughts!'}),
             'rating':forms.NumberInput(attrs={'placeholder':'Give a grade from 0 to 6'})

        }

        error_messages={
            'title':{'required':'Please provide a title!'},
            'content':{'required':'Please provide a comment!'},
            'rating':{'required':'Don\'t forget to give a grade!'}
        }


    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title)<=2:
            raise ValidationError('Title must be over 2 characters long!')
        if len(title)>50:
            raise ValidationError('Title must be less than 50 characters long!')
        return title

    def clean_content(self):
        content = self.cleaned_data.get('content')
        bad_words = [
            'idiot',
            'moron',
            'stupid',
            'dumbass',
            'asshole',
            'bastard',
            'bitch',
            'fuck',
            'fucking',
            'shit',
            'bullshit',
            'motherfucker',
            'dickhead',
            'retard',
            'scumbag',
        ]

        self.instance.is_flagged =any(i for i in bad_words if i in content.lower())

        if len(content)<10:
            raise ValidationError('Your comment must be over 10 characters long!')
        if len(content)>250:
            raise ValidationError('Your comment must be less than 250 characters long!')

        return content



class ReviewCreateForm(ReviewBaseForm):
    ...

class ReviewEditForm(ReviewBaseForm):
    ...

class ReviewDeleteForm(DisabledFormMixin, ReviewBaseForm):
    class Meta:
        model = Review
        fields = ['title', 'content', 'rating']


