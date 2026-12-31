from django.core.management.base import BaseCommand

from store.models import Product

PRODUCTS = [
    ("Wireless Headphones", "Over-ear headphones with 30-hour battery life.", 2499, 15, "🎧"),
    ("Smart Watch", "Tracks steps, heart rate and sleep.", 3299, 10, "⌚"),
    ("Backpack", "Water-resistant, fits a 15-inch laptop.", 1199, 25, "🎒"),
    ("Coffee Mug", "350 ml ceramic mug.", 299, 50, "☕"),
    ("Desk Lamp", "LED lamp with three brightness levels.", 899, 20, "💡"),
    ("Notebook Set", "Three ruled notebooks, 200 pages each.", 349, 40, "📓"),
]


class Command(BaseCommand):
    help = "Add sample products"

    def handle(self, *args, **options):
        for name, description, price, stock, icon in PRODUCTS:
            Product.objects.get_or_create(
                name=name,
                defaults={"description": description, "price": price, "stock": stock, "icon": icon},
            )
        self.stdout.write(self.style.SUCCESS("Sample products ready."))
