from decimal import Decimal
from unittest.mock import patch
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase, Client
from django.urls import reverse
from store.models import Product
from .models import Order, OrderItem


class DemoCheckoutTests(TestCase):
    def setUp(self):
        call_command("seed_demo", verbosity=0)
        self.product = Product.objects.get(slug="demo-tee")
        self.shipping = {
            "full_name": "Example Customer", "email": "customer@example.com",
            "address1": "Example Lane", "city": "Example City",
        }

    def add(self):
        self.client.post(reverse("cart-add"), {"product_id": self.product.pk, "product_quantity": 2})

    def test_checkout_requires_valid_shipping_and_nonempty_cart(self):
        self.assertEqual(self.client.post(reverse("complete-order"), self.shipping).status_code, 400)
        self.add()
        self.assertEqual(self.client.get(reverse("checkout")).status_code, 200)
        self.assertContains(self.client.get(reverse("checkout")), "No money is collected")
        self.assertEqual(self.client.post(reverse("complete-order"), {}).status_code, 400)
        self.assertEqual(Order.objects.count(), 0)

    def test_guest_demo_order_uses_live_catalog_price_and_clears_cart(self):
        self.add()
        Product.objects.filter(pk=self.product.pk).update(price=Decimal("25.50"))
        response = self.client.post(reverse("complete-order"), {**self.shipping, "total": "0.01"})
        self.assertRedirects(response, reverse("payment-success"))
        order = Order.objects.get()
        self.assertEqual(order.total, Decimal("51.00"))
        self.assertEqual(OrderItem.objects.get().quantity, 2)
        self.assertIsNone(order.user)
        self.assertEqual(self.client.session["session_key"], {})
        self.assertEqual(self.client.post(reverse("complete-order"), self.shipping).status_code, 400)
        self.assertEqual(Order.objects.count(), 1)

    def test_order_writes_are_atomic(self):
        self.add()
        with patch("payment.views.OrderItem.objects.bulk_create", side_effect=RuntimeError("synthetic failure")):
            with self.assertRaises(RuntimeError):
                self.client.post(reverse("complete-order"), self.shipping)
        self.assertEqual(Order.objects.count(), 0)

    def test_order_tracking_is_owner_scoped(self):
        user = User.objects.create_user("demo-user", password="synthetic-test-pass")
        self.client.force_login(user)
        self.add()
        self.client.post(reverse("complete-order"), self.shipping)
        self.assertContains(self.client.get(reverse("track-orders")), "Demo Cotton Tee")
        other = User.objects.create_user("demo-other", password="synthetic-test-pass")
        self.client.force_login(other)
        self.assertNotContains(self.client.get(reverse("track-orders")), "Demo Cotton Tee")

    def test_mutations_enforce_csrf(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse("cart-add"), {"product_id": self.product.pk, "product_quantity": 1}).status_code, 403)
        self.assertEqual(client.post(reverse("complete-order"), self.shipping).status_code, 403)
