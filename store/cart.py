"""Shopping cart stored in the session as {product_id: quantity}."""
from .models import Product

KEY = "cart"


def set_quantity(request, product, quantity):
    cart = request.session.get(KEY, {})
    quantity = min(quantity, product.stock)
    if quantity > 0:
        cart[str(product.pk)] = quantity
    else:
        cart.pop(str(product.pk), None)
    request.session[KEY] = cart


def get_items(request):
    cart = request.session.get(KEY, {})
    items = [
        {"product": p, "quantity": cart[str(p.pk)], "subtotal": p.price * cart[str(p.pk)]}
        for p in Product.objects.filter(pk__in=cart.keys())
    ]
    return items, sum(i["subtotal"] for i in items)


def cart_count(request):
    return {"cart_count": sum(request.session.get(KEY, {}).values())}
