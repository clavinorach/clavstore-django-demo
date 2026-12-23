"""Session cart whose prices are always read from the local catalog."""
from decimal import Decimal
from store.models import Product

MAX_QUANTITY = 100


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.get("session_key", {})
        if not isinstance(self.cart, dict):
            self.cart = {}
        self.session["session_key"] = self.cart

    def add(self, product, product_qty):
        if not 1 <= product_qty <= MAX_QUANTITY:
            raise ValueError("Invalid quantity.")
        self.cart[str(product.pk)] = {"qty": product_qty}
        self.session.modified = True

    def delete(self, product):
        self.cart.pop(str(product), None)
        self.session.modified = True

    def update(self, product, qty):
        if not 1 <= qty <= MAX_QUANTITY:
            raise ValueError("Invalid quantity.")
        if str(product) not in self.cart:
            raise KeyError(product)
        self.cart[str(product)] = {"qty": qty}
        self.session.modified = True

    def __iter__(self):
        ids = [key for key in self.cart if str(key).isdigit()]
        products = Product.objects.in_bulk(ids)
        for key in list(self.cart):
            product = products.get(int(key)) if str(key).isdigit() else None
            item = self.cart[key]
            qty = item.get("qty") if isinstance(item, dict) else None
            if product is None or not isinstance(qty, int) or not 1 <= qty <= MAX_QUANTITY:
                self.delete(key)
                continue
            yield {"product": product, "qty": qty, "price": product.price,
                   "total": product.price * qty}

    def __len__(self):
        return sum(item["qty"] for item in self)

    def get_total(self):
        return sum((item["total"] for item in self), Decimal("0.00"))

    def clear(self):
        self.cart.clear()
        self.session.modified = True
