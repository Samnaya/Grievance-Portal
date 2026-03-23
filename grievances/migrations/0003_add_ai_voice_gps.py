from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('grievances', '0002_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # Location: add centroid coords
        migrations.AddField(
            model_name='location',
            name='latitude',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='location',
            name='longitude',
            field=models.FloatField(blank=True, null=True),
        ),

        # Complaint: voice
        migrations.AddField(
            model_name='complaint',
            name='voice_recording',
            field=models.FileField(blank=True, null=True, upload_to='voice/', verbose_name='Voice Recording'),
        ),
        migrations.AddField(
            model_name='complaint',
            name='voice_language',
            field=models.CharField(
                blank=True, max_length=10, verbose_name='Voice Language',
                choices=[('en-IN', 'English'), ('hi-IN', 'Hindi'), ('ml-IN', 'Malayalam')]
            ),
        ),

        # Complaint: GPS
        migrations.AddField(
            model_name='complaint',
            name='gps_latitude',
            field=models.FloatField(blank=True, null=True, verbose_name='GPS Latitude'),
        ),
        migrations.AddField(
            model_name='complaint',
            name='gps_longitude',
            field=models.FloatField(blank=True, null=True, verbose_name='GPS Longitude'),
        ),
        migrations.AddField(
            model_name='complaint',
            name='gps_accuracy',
            field=models.FloatField(blank=True, null=True, verbose_name='GPS Accuracy (m)'),
        ),

        # Complaint: AI fields
        migrations.AddField(
            model_name='complaint',
            name='ai_verdict',
            field=models.CharField(
                choices=[('PENDING','Not Analysed'),('PASS','AI Verified'),
                         ('REVIEW','Needs Manual Review'),('FAIL','AI Flagged')],
                default='PENDING', max_length=10, verbose_name='AI Verdict'
            ),
        ),
        migrations.AddField(
            model_name='complaint',
            name='ai_confidence',
            field=models.FloatField(blank=True, null=True, verbose_name='AI Confidence %'),
        ),
        migrations.AddField(
            model_name='complaint',
            name='ai_reason',
            field=models.TextField(blank=True, verbose_name='AI Reason'),
        ),
        migrations.AddField(
            model_name='complaint',
            name='ai_override_by',
            field=models.ForeignKey(
                blank=True, null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='ai_overrides',
                to=settings.AUTH_USER_MODEL,
                verbose_name='AI Override By'
            ),
        ),
        migrations.AddField(
            model_name='complaint',
            name='ai_override_reason',
            field=models.TextField(blank=True, verbose_name='AI Override Reason'),
        ),

        # New model: status audit log
        migrations.CreateModel(
            name='ComplaintStatusLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('old_status', models.CharField(max_length=20)),
                ('new_status', models.CharField(max_length=20)),
                ('remarks',    models.TextField(blank=True)),
                ('changed_at', models.DateTimeField(auto_now_add=True)),
                ('changed_by', models.ForeignKey(
                    null=True, on_delete=django.db.models.deletion.SET_NULL,
                    to=settings.AUTH_USER_MODEL
                )),
                ('complaint', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='status_logs', to='grievances.complaint'
                )),
            ],
            options={'ordering': ['changed_at']},
        ),
    ]
