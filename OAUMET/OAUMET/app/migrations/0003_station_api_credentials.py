from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("app", "0002_remove_posts")]
    operations = [
        migrations.AddField(
            model_name="station",
            name="api_token_hash",
            field=models.CharField(blank=True, editable=False, max_length=64),
        ),
        migrations.AddField(
            model_name="station",
            name="last_seen_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
