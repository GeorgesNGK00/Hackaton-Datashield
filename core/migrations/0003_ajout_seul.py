from django.db import migrations
from core.models import TRIGGERS


class Migration(migrations.Migration):
    dependencies = [("core", "0002_cahier")]
    operations = [migrations.RunSQL(sql, migrations.RunSQL.noop) for sql in TRIGGERS]
