"""Local simulated checkout; no gateway or payment collection."""
from decimal import Decimal
from django.db import transaction
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from cart.cart import Cart
from .forms import DemoCheckoutForm
from .models import ShippingAddress, Order, OrderItem


def checkout(request):
    cart = Cart(request)
    if not len(cart):
        return redirect("cart-summary")
    shipping = None
    if request.user.is_authenticated:
        shipping = ShippingAddress.objects.filter(user=request.user).first()
    initial = ({field: getattr(shipping, field, "") for field in DemoCheckoutForm.base_fields}
               if shipping else {})
    return render(request, "payment/checkout.html",
                  {"form": DemoCheckoutForm(initial=initial)})


@require_POST
def complete_order(request):
    cart = Cart(request)
    items = list(cart)
    if not items:
        return render(request, "payment/checkout.html",
                      {"form": DemoCheckoutForm(request.POST), "error": "Your cart is empty."}, status=400)
    form = DemoCheckoutForm(request.POST)
    if not form.is_valid():
        return render(request, "payment/checkout.html", {"form": form}, status=400)
    info = form.cleaned_data
    address = "\n".join(info[key] for key in
                        ["address1", "address2", "city", "state", "zipcode"] if info[key])
    total = sum((item["total"] for item in items), Decimal("0.00"))
    if total > Decimal("999999.99"):
        return render(request, "payment/checkout.html", {"form": form, "error": "Order exceeds demo limit."}, status=400)
    user = request.user if request.user.is_authenticated else None
    with transaction.atomic():
        order = Order.objects.create(full_name=info["full_name"], email=info["email"],
                                     shipping_address=address, total=total, user=user)
        OrderItem.objects.bulk_create([
            OrderItem(order=order, product=item["product"], quantity=item["qty"],
                      price=item["price"], user=user) for item in items
        ])
    cart.clear()
    request.session["last_demo_order"] = order.pk
    return redirect("payment-success")


def payment_success(request):
    order_id = request.session.get("last_demo_order")
    if not order_id:
        return redirect("store")
    return render(request, "payment/payment-success.html", {"order_id": order_id})


def payment_failed(request):
    return render(request, "payment/payment-failed.html")
