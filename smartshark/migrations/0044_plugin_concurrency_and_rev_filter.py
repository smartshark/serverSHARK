# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('smartshark', '0043_plugin_batch_size_and_job_revision_hash'),
    ]

    operations = [
        migrations.AddField(
            model_name='plugin',
            name='max_concurrent_jobs',
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='plugin',
            name='rev_filter',
            field=models.CharField(blank=True, max_length=128, null=True),
        ),
    ]
