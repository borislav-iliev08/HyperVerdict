from django.db import migrations


def create_group_clients(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.get_or_create(name='Clients')


def reverse_client_group(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name='Clients').delete()


def create_group_experts(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.get_or_create(name='Experts')


def reverse_experts_group(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name='Experts').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.RunPython(
            create_group_clients,
            reverse_code=reverse_client_group
        ),
        migrations.RunPython(
            create_group_experts,
            reverse_code=reverse_experts_group
        ),
    ]