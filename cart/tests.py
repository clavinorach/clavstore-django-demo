from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from store.models import Product


class CartTests(TestCase):
    def setUp(self):
        call_command("seed_demo", verbosity=0)
        self.product = Product.objects.get(slug="demo-tee")

    def post(self, name, **data):
        return self.client.post(reverse(name), {"product_id": self.product.pk, **data})

    def test_add_update_remove(self):
        add = self.post("cart-add", product_quantity=2)
        self.assertEqual(add.json(), {"qty": 2, "total": "49.80"})
        response = self.client.get(reverse("cart-summary"))
        self.assertContains(response, "Demo Cotton Tee")
        self.assertContains(response, "49.80")
        self.assertEqual(self.post("cart-update", product_quantity=3).json()["total"], "74.70")
        self.assertEqual(self.post("cart-delete").json()["qty"], 0)

    def test_invalid_quantities_and_methods(self):
        for value in ["-1", "0", "1.5", "junk", "101"]:
            self.assertEqual(self.post("cart-add", product_quantity=value).status_code, 400)
        self.assertEqual(self.client.get(reverse("cart-add")).status_code, 405)
        self.assertEqual(self.post("cart-update", product_quantity=1).status_code, 404)

    def test_deleted_product_does_not_leave_stale_cart(self):
        self.post("cart-add", product_quantity=1)
        self.product.delete()
        self.assertEqual(self.client.get(reverse("cart-summary")).status_code, 200)
        self.assertEqual(self.client.session["session_key"], {})
