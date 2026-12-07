import experts.storage
import django.core.validators
import experts.valdators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('experts', '0008_alter_expertslisting_proof_of_education'),
    ]

    operations = [
        migrations.AlterField(
            model_name='expertslisting',
            name='proof_of_education',
            field=models.FileField(
                storage=experts.storage.ProofOfEducationCloudinaryStorage(),
                upload_to='',
                validators=[
                    django.core.validators.FileExtensionValidator(['pdf', 'jpg', 'jpeg', 'png']),
                    experts.valdators.file_size_validator,
                    experts.valdators.validate_file_content,
                ],
            ),
        ),
    ]
