from django.db import migrations


GROUP_PERMISSIONS = {
    'Clients': [
        ('accounts', 'profile', 'view'),
        ('accounts', 'profile', 'change'),
        ('accounts', 'profilebaseuser', 'delete'),
        ('experts', 'expertslisting', 'view'),

        ('reviews', 'review', 'view'),
        ('reviews', 'review', 'add'),
        ('reviews', 'review', 'change'),
        ('reviews', 'review', 'delete'),

        ('appointments', 'appointment', 'view'),
        ('appointments', 'appointment', 'add'),

        ('communications', 'conversation', 'view'),

        ('communications', 'message', 'view'),
        ('communications', 'message', 'add'),
        ('communications', 'message', 'change'),],

    'Experts': [
        ('accounts', 'profile', 'view'),
        ('accounts', 'profile', 'change'),
        ('accounts', 'profilebaseuser', 'delete'),

        ('experts', 'expertslisting', 'view'),
        ('experts', 'expertslisting', 'add'),
        ('experts', 'expertslisting', 'change'),
        ('experts', 'expertslisting', 'delete'),

        ('reviews', 'review', 'view'),

        ('appointments', 'appointment', 'view'),
        ('appointments', 'appointment', 'change'),

        ('communications', 'conversation', 'view'),

        ('communications', 'message', 'view'),
        ('communications', 'message', 'add'),
        ('communications', 'message', 'change'),],}


def assign_permissions(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')
    ContentType = apps.get_model('contenttypes', 'ContentType')

    database = schema_editor.connection.alias

    for group_name, permissions in GROUP_PERMISSIONS.items():
        group, _ = Group.objects.using(database).get_or_create(name=group_name)

        for app_label, model_name, action in permissions:
            model = apps.get_model(app_label, model_name)
            content_type, _ = ContentType.objects.using(database).get_or_create(
                app_label=app_label,
                model=model_name)
            codename = f'{action}_{model_name}'

            permission, _ = Permission.objects.using(database).get_or_create(
                content_type=content_type,
                codename=codename,
                defaults={'name': f'Can {action} {model._meta.verbose_name}'})

            group.permissions.add(permission)


def remove_permissions(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

    database = schema_editor.connection.alias

    for group_name, permissions in GROUP_PERMISSIONS.items():
        try:
            group = Group.objects.using(database).get(name=group_name)
        except Group.DoesNotExist:
            continue

        for app_label, model_name, action in permissions:
            codename = f'{action}_{model_name}'

            try:
                permission = Permission.objects.using(database).get(
                    content_type__app_label=app_label,
                    content_type__model=model_name,
                    codename=codename)
                group.permissions.remove(permission)
            except Permission.DoesNotExist:
                continue


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0010_alter_profile_age'),
        ('experts', '0007_alter_specializations_category'),
        ('reviews', '0004_alter_review_is_flagged'),
        ('appointments', '0002_alter_appointment_client_and_more'),
        ('communications', '0001_initial'),
        ('auth', '0012_alter_user_first_name_max_length'),
        ('contenttypes', '0002_remove_content_type_name'),
    ]

    operations = [
        migrations.RunPython(
            assign_permissions,
            remove_permissions
        ),
    ]