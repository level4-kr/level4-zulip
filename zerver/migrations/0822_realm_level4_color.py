from django.db import migrations, models
from django.db.backends.base.schema import BaseDatabaseSchemaEditor
from django.db.migrations.state import StateApps

import zerver.models.realms


def spread_colors(apps: StateApps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    """Level4 Chat: each organization there is gets a colour, few of them alike."""
    Realm = apps.get_model("zerver", "Realm")
    used: list[str] = []
    for realm in Realm.objects.order_by("id"):
        realm.level4_color = zerver.models.realms.level4_color_for_new_realm(used)
        realm.save(update_fields=["level4_color"])
        used.append(realm.level4_color)


class Migration(migrations.Migration):
    dependencies = [
        ("zerver", "0821_merge"),
    ]

    operations = [
        migrations.AddField(
            model_name="realm",
            name="level4_color",
            field=models.CharField(
                default=zerver.models.realms.random_level4_color, max_length=7
            ),
        ),
        migrations.RunPython(spread_colors, reverse_code=migrations.RunPython.noop, elidable=True),
    ]
