import django.db.models.deletion
import uuid
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Announcement',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('announcement_id', models.CharField(max_length=128, unique=True)),
                ('cik', models.CharField(db_index=True, max_length=20)),
                ('ticker', models.CharField(db_index=True, max_length=16)),
                ('form', models.CharField(default='8-K', max_length=20)),
                ('title', models.CharField(blank=True, max_length=500)),
                ('document_date', models.DateField(blank=True, null=True)),
                ('published_at', models.DateTimeField(db_index=True)),
                ('document_body', models.TextField()),
                ('source_metadata', models.JSONField(default=dict)),
                ('content_hash', models.CharField(db_index=True, max_length=64)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'ordering': ('published_at', 'announcement_id'),
                'constraints': [models.UniqueConstraint(fields=('cik', 'published_at', 'content_hash'), name='unique_company_announcement_content')],
            },
        ),
        migrations.CreateModel(
            name='ClassificationRequest',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('request_id', models.CharField(max_length=128, unique=True)),
                ('processing_mode', models.CharField(choices=[('FULL_CLASSIFICATION', 'Full Classification')], max_length=32)),
                ('provider', models.CharField(choices=[('OPENAI_API', 'Openai Api'), ('MANUAL_CHATGPT', 'Manual Chatgpt')], default='OPENAI_API', max_length=32)),
                ('status', models.CharField(choices=[('PENDING', 'Pending'), ('PROCESSING', 'Processing'), ('COMPLETED', 'Completed'), ('FAILED', 'Failed'), ('AWAITING_MANUAL_CLASSIFICATION', 'Awaiting Manual Classification')], default='PENDING', max_length=40)),
                ('model_identifier', models.CharField(blank=True, max_length=128)),
                ('prompt_version', models.CharField(max_length=32)),
                ('schema_version', models.CharField(max_length=32)),
                ('factual_summary_version', models.CharField(max_length=32)),
                ('input_hash', models.CharField(max_length=64)),
                ('historical_context_hash', models.CharField(max_length=64)),
                ('historical_window_start', models.DateTimeField(null=True)),
                ('historical_window_end', models.DateTimeField(null=True)),
                ('historical_announcement_count', models.PositiveIntegerField(default=0)),
                ('historical_summary_count', models.PositiveIntegerField(default=0)),
                ('missing_summary_count', models.PositiveIntegerField(default=0)),
                ('historical_context_complete', models.BooleanField(default=True)),
                ('request_payload', models.JSONField()),
                ('api_response_id', models.CharField(blank=True, max_length=128)),
                ('input_tokens', models.PositiveIntegerField(default=0)),
                ('cached_input_tokens', models.PositiveIntegerField(default=0)),
                ('output_tokens', models.PositiveIntegerField(default=0)),
                ('estimated_cost_usd', models.DecimalField(decimal_places=6, default=0, max_digits=12)),
                ('processing_duration_ms', models.PositiveIntegerField(default=0)),
                ('attempt_count', models.PositiveIntegerField(default=0)),
                ('error_details', models.JSONField(default=dict)),
                ('started_at', models.DateTimeField(null=True)),
                ('completed_at', models.DateTimeField(null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('announcement', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='classification_requests', to='fundamental_analysis.announcement')),
            ],
        ),
        migrations.CreateModel(
            name='FactualSummary',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('version', models.CharField(max_length=32)),
                ('summary', models.JSONField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('announcement', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='factual_summaries', to='fundamental_analysis.announcement')),
                ('source_classification_request', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, to='fundamental_analysis.classificationrequest')),
            ],
        ),
        migrations.CreateModel(
            name='AnnouncementClassification',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('catalysts', models.JSONField()),
                ('sentiment', models.CharField(max_length=16)),
                ('novelty', models.CharField(max_length=16)),
                ('durability', models.CharField(max_length=24)),
                ('result', models.JSONField()),
                ('classified_at', models.DateTimeField(auto_now_add=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('factual_summary', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='classifications', to='fundamental_analysis.factualsummary')),
                ('request', models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name='classification', to='fundamental_analysis.classificationrequest')),
            ],
        ),
        migrations.AddConstraint(
            model_name='classificationrequest',
            constraint=models.UniqueConstraint(fields=('announcement', 'processing_mode', 'model_identifier', 'prompt_version', 'schema_version', 'input_hash', 'historical_context_hash'), name='unique_identical_classification_request'),
        ),
        migrations.AddConstraint(
            model_name='factualsummary',
            constraint=models.UniqueConstraint(fields=('announcement', 'version'), name='unique_factual_summary_version'),
        ),
    ]
