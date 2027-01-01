from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("evaluations", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="scorecard",
            old_name="logic_score",
            new_name="user_logic_score",
        ),
        migrations.RenameField(
            model_name="scorecard",
            old_name="evidence_score",
            new_name="user_evidence_score",
        ),
        migrations.RenameField(
            model_name="scorecard",
            old_name="rhetoric_score",
            new_name="user_rhetoric_score",
        ),
        migrations.RenameField(
            model_name="scorecard",
            old_name="adherence_score",
            new_name="user_adherence_score",
        ),
        migrations.AddField(
            model_name="scorecard",
            name="ai_logic_score",
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="scorecard",
            name="ai_evidence_score",
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="scorecard",
            name="ai_rhetoric_score",
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="scorecard",
            name="ai_adherence_score",
            field=models.FloatField(blank=True, null=True),
        ),
    ]
