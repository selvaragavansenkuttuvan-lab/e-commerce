from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import cart
from .forms import CheckoutForm
from .models import Order, OrderItem, Product


class OutOfStock(Exception):
    pass


def product_list(request):
    query = request.GET.get("q", "").strip()
    products = Product.objects.all()
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    return render(request, "store/product_list.html", {"products": products, "query": query})


def product_detail(request, pk):
    return render(request, "store/product_detail.html", {"product": get_object_or_404(Product, pk=pk)})


def cart_view(request):
    items, total = cart.get_items(request)
    return render(request, "store/cart.html", {"items": items, "total": total})


@require_POST
def cart_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        quantity = 1
    if "add" in request.POST:
        quantity = max(quantity, 0) + request.session.get(cart.KEY, {}).get(str(pk), 0)
    cart.set_quantity(request, product, quantity)
    if quantity > product.stock:
        messages.warning(request, f"Only {product.stock} of {product.name} in stock.")
    return redirect("cart")


@login_required
def checkout(request):
    items, total = cart.get_items(request)
    if not items:
        return redirect("cart")

    form = CheckoutForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            # All or nothing: any stock failure rolls back the whole order.
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.total = total
                order.save()
                for item in items:
                    product, quantity = item["product"], item["quantity"]
                    updated = Product.objects.filter(pk=product.pk, stock__gte=quantity).update(
                        stock=F("stock") - quantity
                    )
                    if not updated:
                        raise OutOfStock(product.name)
                    OrderItem.objects.create(
                        order=order, product=product, price=product.price, quantity=quantity
                    )
        except OutOfStock as error:
            messages.error(request, f"Not enough stock for {error}. Please update your cart.")
            return redirect("cart")
        del request.session[cart.KEY]
        messages.success(request, "Order placed successfully.")
        return redirect("order_detail", pk=order.pk)

    return render(request, "store/checkout.html", {"form": form, "items": items, "total": total})


@login_required
def order_list(request):
    return render(request, "store/order_list.html", {"orders": request.user.orders.all()})


@login_required
def order_detail(request, pk):
    # Filtering by user stops people from reading each other's orders.
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, "store/order_detail.html", {"order": order})


def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("product_list")
    return render(request, "registration/register.html", {"form": form})
