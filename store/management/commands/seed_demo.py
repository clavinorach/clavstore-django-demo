from decimal import Decimal
from django.core.management.base import BaseCommand
from store.models import Category, Product


class Command(BaseCommand):
    help = "Create three fictional catalog products, without creating accounts or orders."

    def handle(self, *args, **options):
        accessories, _ = Category.objects.get_or_create(slug="accessories", defaults={"name": "Accessories"})
        clothing, _ = Category.objects.get_or_create(slug="clothing", defaults={"name": "Clothing"})
        for category, slug, title, price in [
            (clothing, "demo-tee", "Demo Cotton Tee", "24.90"),
            (clothing, "demo-jacket", "Demo Canvas Jacket", "59.00"),
            (accessories, "demo-bag", "Demo Weekend Bag", "39.50"),
        ]:
            Product.objects.get_or_create(slug=slug, defaults={
                "category": category, "title": title, "brand": "Clavstore Demo",
                "description": "A fictional product for local testing.",
                "price": Decimal(price), "image": "",
            })
        self.stdout.write(self.style.SUCCESS("Demo catalog ready. No customer data created."))
