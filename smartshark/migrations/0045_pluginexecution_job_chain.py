# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('smartshark', '0044_plugin_concurrency_and_rev_filter'),
    ]

    operations = [
        migrations.AddField(
            model_name='pluginexecution',
            name='job_chain',
            field=models.CharField(blank=True, max_length=64, null=True),
        ),
    ]
