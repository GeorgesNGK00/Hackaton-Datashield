from django.db import migrations, models
from core import chiffrement


def chiffrer(apps, schema_editor):
    for f in apps.get_model("core", "DossierMedical").objects.all():
        f.dek_chiffree, f.donnees = chiffrement.sceller(
            {"groupe_sanguin": f.groupe_sanguin, "allergies": f.allergies},
            f"dossier:{f.etudiant_id}".encode())
        f.save()


class Migration(migrations.Migration):
    dependencies = [("core", "0004_accesurgence_dossiermedical_notification")]
    operations = [
        migrations.AddField("dossiermedical", "dek_chiffree", models.BinaryField(default=b""), preserve_default=False),
        migrations.AddField("dossiermedical", "donnees", models.BinaryField(default=b""), preserve_default=False),
        migrations.RunPython(chiffrer),
        migrations.RemoveField("dossiermedical", "groupe_sanguin"),
        migrations.RemoveField("dossiermedical", "allergies"),
    ]
