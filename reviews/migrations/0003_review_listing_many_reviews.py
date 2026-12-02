from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('reviews', '0002_review_experts_listing'),
    ]

    operations = [
        migrations.AlterField(
            model_name='review',
            name='experts_listing',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='reviews',
                to='experts.expertslisting',
            ),
        ),
    ]
