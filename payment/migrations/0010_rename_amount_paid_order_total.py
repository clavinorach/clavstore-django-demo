from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("payment", "0009_order_orderitem")]
    operations = [
        migrations.RenameField(
            model_name="order",
            old_name="amount_paid",
            new_name="total",
        ),
    ]
