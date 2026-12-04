# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('smartshark', '0040_slurm_resources'),
    ]

    operations = [
        migrations.AddField(
            model_name='plugin',
            name='default_constraint',
            field=models.CharField(blank=True, max_length=128, null=True),
        ),
        migrations.AddField(
            model_name='plugin',
            name='default_cores_per_job',
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='plugin',
            name='default_gres',
            field=models.CharField(blank=True, max_length=64, null=True),
        ),
        migrations.AddField(
            model_name='plugin',
            name='default_mem',
            field=models.CharField(blank=True, max_length=32, null=True),
        ),
        migrations.AddField(
            model_name='plugin',
            name='default_queue',
            field=models.CharField(blank=True, max_length=128, null=True),
        ),
        migrations.AddField(
            model_name='plugin',
            name='default_time_limit',
            field=models.CharField(blank=True, max_length=32, null=True),
        ),
    ]
