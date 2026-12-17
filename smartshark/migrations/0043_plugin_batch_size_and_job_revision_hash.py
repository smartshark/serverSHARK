# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('smartshark', '0042_argument_default_value'),
    ]

    operations = [
        migrations.AddField(
            model_name='plugin',
            name='batch_size',
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='job',
            name='revision_hash',
            field=models.TextField(blank=True, default=None, null=True),
        ),
    ]
