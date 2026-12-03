from pathlib import Path

from django import forms
from django.core.exceptions import ValidationError

from experts.models import ExpertsListing
from hyperverdict.mixins import DisabledFormMixin

class ExpertsListingBaseForm(forms.ModelForm):
    class Meta:
        model = ExpertsListing
        fields='__all__'

class ExpertsListingsCreateForm(forms.ModelForm):
    class Meta:
        model = ExpertsListing
        fields = [
            'title',
            'description',
            'specialization',
            'experience_years',
            'consultation_price',
            'city',
            'proof_of_education',
        ]


        widgets={
            'title':forms.TextInput(attrs={'placeholder':'Name of your listing!'}),
            'description':forms.Textarea(attrs={'rows':6,'placeholder':'Description of the listing!'}),
            'specialization':forms.CheckboxSelectMultiple(),
            'experience_years':forms.NumberInput(attrs={'placeholder':'How many years are you in the niche!'}),
            'consultation_price':forms.NumberInput(attrs={'step':0.01,'placeholder':'Consultation price.'}),
            'city':forms.TextInput(attrs={'placeholder':'Which city do you provide your services in?'}),
            'proof_of_education': forms.ClearableFileInput(attrs={'accept': '.pdf,.jpg,.jpeg,.png'}),
        }

        error_messages={
            'title':{'required':'Please provide title for your listing!'},
            'description':{'required':'Please describe your listing!'},
            'specialization':{'required':'Please select at least one professional specialization!'},
            'experience_years':{'required':'Please enter your years of professional experience.'},
            'consultation_price':{'required':"Please enter your consultation price."},
            'city':{'required':"Please enter your city of practice."},
            'proof_of_education': {'required': 'Please upload proof of your professional education.'}
        }

        labels={
            'title':'Listing Title',
            'description':'Professional Description',
            'specialization':'Professional Specializations',
            'experience_years':'Years of Experience',
            'consultation_price':'Consultation Price (€)',
            'city':'City of Practice',
            'proof_of_education': 'Proof of Professional Education',
        }
        help_texts = {
            'proof_of_education': (
                'Upload a document or image proving your professional education. '
                'Accepted formats: PDF, JPG, JPEG, PNG'),
        }

    def clean_consultation_price(self):
        consultation_price= self.cleaned_data.get('consultation_price')
        if consultation_price < 1:
            raise ValidationError("Price can't be less than 1€")
        return consultation_price

    def clean_description(self):
        description = self.cleaned_data.get('description')
        if len(description)<20:
            raise ValidationError('Description must be at least 20 symbols long!')
        return description

    def clean_title(self):
        title = self.cleaned_data.get('title')
        if title.strip() == '':
            raise ValidationError('Title cant contain only whitespaces!')

        if len(title)<5 or len(title)>40:
            raise ValidationError('Title must be between 5 and 40 symbols long!')

        return title

    def clean_experience_years(self):
        experience = self.cleaned_data.get('experience_years')
        if experience < 1 or experience>50:
            raise ValidationError('Experience must be between 1 and 50 years.')
        return experience

    def clean_city(self):
        city =self.cleaned_data.get('city')
        if city.strip() =='':
            raise ValidationError('City cant contain only whitespaces!')

        if len(city)>20 or len(city)<2:
            raise ValidationError('City must be between 2 and 20 symbols long!')

        return city

    def clean_proof_of_education(self):
        proof_of_education = self.cleaned_data.get('proof_of_education')

        allowed_extensions = {'.pdf', '.jpg', '.jpeg', '.png'}
        extension = Path(proof_of_education.name).suffix.lower()
        if extension not in allowed_extensions:
            raise ValidationError('Only PDF, JPG, JPEG and PNG files are allowed.')



        return proof_of_education


class ExpertsListingsEditForm(ExpertsListingsCreateForm):
    class Meta(ExpertsListingsCreateForm.Meta):
        fields = [
            'description',
            'specialization',
            'experience_years',
            'consultation_price',
            'city'
        ]

class ExpertsListingDeleteForm(DisabledFormMixin,ExpertsListingBaseForm):
    class Meta(ExpertsListingBaseForm.Meta):
        fields = [
            'title',
            'description',
            'specialization',
            'experience_years',
            'consultation_price',
            'city',
            'proof_of_education',
        ]
