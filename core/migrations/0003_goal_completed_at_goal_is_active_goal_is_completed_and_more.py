from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_step'),
    ]

    operations = [
        migrations.AddField(
            model_name='goal',
            name='completed_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='goal',
            name='is_active',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='goal',
            name='is_completed',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='goal',
            name='memo',
            field=models.TextField(blank=True, default=''),
        ),
        migrations.AddField(
            model_name='step',
            name='completed_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
