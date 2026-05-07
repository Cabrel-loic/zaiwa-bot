from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('chat', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='message',
            name='responded_at',
            field=models.DateTimeField(blank=True, null=True, verbose_name='Responded At'),
        ),
        migrations.AddField(
            model_name='message',
            name='response_status',
            field=models.CharField(
                choices=[('pending', 'Pending'), ('success', 'Success'), ('error', 'Error')],
                default='pending',
                max_length=20,
                verbose_name='Response Status',
            ),
        ),
        migrations.AddField(
            model_name='message',
            name='response_time_seconds',
            field=models.FloatField(blank=True, null=True, verbose_name='Response Time (seconds)'),
        ),
        migrations.AlterModelOptions(
            name='message',
            options={
                'ordering': ['timestamp'],
                'verbose_name': 'Message',
                'verbose_name_plural': 'Messages',
            },
        ),
        migrations.AddIndex(
            model_name='message',
            index=models.Index(fields=['timestamp'], name='chat_msg_time_idx'),
        ),
        migrations.AddIndex(
            model_name='message',
            index=models.Index(fields=['user', 'timestamp'], name='chat_msg_user_time_idx'),
        ),
        migrations.AddIndex(
            model_name='message',
            index=models.Index(fields=['chat', 'timestamp'], name='chat_msg_chat_time_idx'),
        ),
        migrations.AddIndex(
            model_name='message',
            index=models.Index(fields=['response_status', 'timestamp'], name='chat_msg_status_time_idx'),
        ),
    ]
