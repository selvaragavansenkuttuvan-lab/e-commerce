from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Order, Product


class StoreTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(name="Mug", description="A mug", price=100, stock=5)
        self.details = {"full_name": "Asha", "phone": "9000000000", "address": "1 Main Road"}

    def add(self, quantity):
        return self.client.post(reverse("cart_update", args=[self.product.pk]), {"quantity": quantity})

    def test_pages_load(self):
        for url in [reverse("product_list"), reverse("product_detail", args=[self.product.pk]),
                    reverse("cart"), reverse("login"), reverse("register")]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_register_and_order(self):
        self.add(2)
        self.client.post(reverse("register"), {
            "username": "asha", "password1": "Str0ng-Pass-42", "password2": "Str0ng-Pass-42"})
        self.client.post(reverse("checkout"), self.details)
        order = Order.objects.get()
        self.assertEqual(order.total, 200)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        self.assertEqual(self.client.session.get("cart"), None)
        for url in [reverse("order_list"), reverse("order_detail", args=[order.pk])]:
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_cart_limited_to_stock(self):
        self.add(50)
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 5)

    def test_add_increases_quantity(self):
        url = reverse("cart_update", args=[self.product.pk])
        for _ in range(2):
            self.client.post(url, {"quantity": 1, "add": 1})
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 2)

    def test_checkout_requires_login(self):
        self.add(1)
        response = self.client.get(reverse("checkout"))
        self.assertIn(reverse("login"), response.url)

    def test_stock_sold_out_before_checkout(self):
        self.client.force_login(User.objects.create_user("a", password="x"))
        self.add(3)
        Product.objects.update(stock=1)
        self.client.post(reverse("checkout"), self.details)
        self.assertEqual(Order.objects.count(), 0)

    def test_cannot_view_others_order(self):
        owner = User.objects.create_user("owner", password="x")
        order = Order.objects.create(user=owner, **self.details)
        self.client.force_login(User.objects.create_user("other", password="x"))
        self.assertEqual(self.client.get(reverse("order_detail", args=[order.pk])).status_code, 404)
