from django.test import TestCase
from communications.forms import MessageCreateForm, MessageEditForm


class MessageFormsTests(TestCase):
    def setUp(self):
        self.valid_data = {'content': 'Hello, I would like to ask you something.'}

    def test_message_create_form_valid_data__success(self):
        form = MessageCreateForm(data=self.valid_data)

        self.assertTrue(form.is_valid(), form.errors)

    def test_message_create_form_content_required__failed(self):
        form = MessageCreateForm(data={'content': ''})

        self.assertFalse(form.is_valid())
        self.assertIn('content', form.errors)

    def test_message_create_form_content_over_max_length__failed(self):
        data = {'content': 'A' * 151}
        form = MessageCreateForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn('content', form.errors)

    def test_message_edit_form_valid_data__success(self):
        form = MessageEditForm(data=self.valid_data)

        self.assertTrue(form.is_valid(), form.errors)

    def test_message_form_content_widget(self):
        form = MessageCreateForm()

        self.assertEqual(form.fields['content'].widget.attrs['rows'], 3)
        self.assertEqual(form.fields['content'].widget.attrs['placeholder'],'Write your message...')