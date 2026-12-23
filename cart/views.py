from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .cart import Cart, MAX_QUANTITY
from store.models import Product


def cart_summary(request):
    return render(request, "cart/cart-summary.html", {"cart": Cart(request)})


def _positive_int(request, key, maximum=None):
    try:
        value = int(request.POST[key])
    except (KeyError, ValueError, TypeError):
        raise ValueError(f"Invalid {key}.")
    if value < 1 or value > (maximum or 2**63-1):
        raise ValueError(f"Invalid {key}.")
    return value


@require_POST
def cart_add(request):
    try:
        product_id = _positive_int(request, "product_id")
        quantity = _positive_int(request, "product_quantity", MAX_QUANTITY)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    product = get_object_or_404(Product, pk=product_id)
    cart = Cart(request)
    cart.add(product, quantity)
    return JsonResponse({"qty": len(cart), "total": cart.get_total()})


@require_POST
def cart_delete(request):
    try:
        product_id = _positive_int(request, "product_id")
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    cart = Cart(request)
    cart.delete(product_id)
    return JsonResponse({"qty": len(cart), "total": cart.get_total()})


@require_POST
def cart_update(request):
    try:
        product_id = _positive_int(request, "product_id")
        quantity = _positive_int(request, "product_quantity", MAX_QUANTITY)
        cart = Cart(request)
        cart.update(product_id, quantity)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    except KeyError:
        return JsonResponse({"error": "Product not in cart."}, status=404)
    return JsonResponse({"qty": len(cart), "total": cart.get_total()})
