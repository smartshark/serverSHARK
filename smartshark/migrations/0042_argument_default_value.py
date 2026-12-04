# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('smartshark', '0041_plugin_slurm_defaults'),
    ]

    operations = [
        migrations.AddField(
            model_name='argument',
            name='default_value',
            field=models.CharField(blank=True, default=None, max_length=300, null=True),
        ),
    ]
