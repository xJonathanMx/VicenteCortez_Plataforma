# La valoración de "día siguiente" se envía 24 horas después del cierre de la ficha,
# así que la fecha programada pasa a tener hora.

import datetime
import zoneinfo

from django.conf import settings
from django.db import migrations, models


def a_medianoche_local(apps, schema_editor):
    """Las valoraciones ya programadas quedan a las 00:00 (hora de Chile) de su fecha, como antes."""
    Valoracion = apps.get_model("core", "Valoracion")
    tz = zoneinfo.ZoneInfo(settings.TIME_ZONE)
    with schema_editor.connection.cursor() as c:
        c.execute("SELECT id, fecha_programada FROM valoracion")
        filas = c.fetchall()
    for pk, valor in filas:
        if isinstance(valor, str):
            dia = datetime.date.fromisoformat(valor[:10])
        elif isinstance(valor, datetime.datetime):
            # Al convertir, la fecha quedó a medianoche UTC.
            dia = (valor.astimezone(datetime.timezone.utc) if valor.tzinfo else valor).date()
        else:
            dia = valor
        Valoracion.objects.filter(pk=pk).update(
            fecha_programada=datetime.datetime.combine(dia, datetime.time(0, 0), tzinfo=tz))


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0008_correo_remitente"),
    ]

    operations = [
        migrations.AlterField(
            model_name="valoracion",
            name="fecha_programada",
            field=models.DateTimeField(db_comment="Fecha programada", verbose_name="fecha programada"),
        ),
        migrations.RunPython(a_medianoche_local, migrations.RunPython.noop),
    ]
