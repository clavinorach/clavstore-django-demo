from decimal import Decimal
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from store.models import Category, Product


class CatalogTests(TestCase):
    def setUp(self):
        call_command("seed_demo", verbosity=0)

    def test_seed_is_idempotent(self):
        call_command("seed_demo", verbosity=0)
        self.assertEqual(Product.objects.count(), 3)
        self.assertEqual(Category.objects.count(), 2)

    def test_catalog_pages_render_without_old_images(self):
        product = Product.objects.get(slug="demo-tee")
        for name, args in [("store", []), ("all_products", []),
                           ("list-category", ["clothing"]), ("product-info", [product.slug])]:
            response = self.client.get(reverse(name, args=args))
            self.assertContains(response, "Demo Cotton Tee")
            self.assertContains(response, "product-placeholder.svg")

    def test_missing_product_returns_404(self):
        response = self.client.get(reverse("product-info", args=["not-a-product"]))
        self.assertEqual(response.status_code, 404)
