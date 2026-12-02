# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('smartshark', '0039_auto_20260629_1116'),
    ]

    operations = [
        migrations.AddField(
            model_name='pluginexecution',
            name='constraint',
            field=models.CharField(blank=True, max_length=128, null=True),
        ),
        migrations.AddField(
            model_name='pluginexecution',
            name='gres',
            field=models.CharField(blank=True, max_length=64, null=True),
        ),
        migrations.AddField(
            model_name='pluginexecution',
            name='mem',
            field=models.CharField(blank=True, max_length=32, null=True),
        ),
        migrations.AddField(
            model_name='pluginexecution',
            name='time_limit',
            field=models.CharField(blank=True, max_length=32, null=True),
        ),
    ]
