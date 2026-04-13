import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Restaurant, Table, Category, MenuItem

class Command(BaseCommand):
    help = 'Creates sample data for the QR ordering system'

    def handle(self, *args, **kwargs):
        # Create standard superuser
        if not User.objects.filter(username='admin').exists():
            user = User.objects.create_superuser('admin', 'admin@example.com', 'admin')
            self.stdout.write(self.style.SUCCESS("Created admin superuser"))
        else:
            user = User.objects.get(username='admin')

        # Create Restaurant
        restaurant, created = Restaurant.objects.get_or_create(
            user=user,
            defaults={
                'name': 'The Great Indian Kitchen',
                'description': 'Authentic traditional Indian food.',
                'address': '123 Curry Street'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"Created restaurant: {restaurant.name}"))

        # Create Tables
        tables = []
        for i in range(1, 6):
            table, t_created = Table.objects.get_or_create(
                restaurant=restaurant, 
                number=i,
                defaults={'label': f'Table {i}'}
            )
            tables.append(table)
            if t_created:
                self.stdout.write(self.style.SUCCESS(f"Created Table {table.number}"))

        # Create Categories
        cats = ['Starters', 'Main Course', 'Desserts', 'Beverages']
        category_objs = []
        for i, c_name in enumerate(cats):
            cat, c_created = Category.objects.get_or_create(
                restaurant=restaurant,
                name=c_name,
                defaults={'sort_order': i}
            )
            category_objs.append(cat)
            if c_created:
                self.stdout.write(self.style.SUCCESS(f"Created Category: {cat.name}"))

        # Create Menu Items
        items = [
            (category_objs[0], 'Paneer Tikka', 'Spicy grilled paneer cubes.', 12.50),
            (category_objs[0], 'Samosa', 'Crispy pastry filled with spiced potatoes.', 6.00),
            (category_objs[1], 'Butter Chicken', 'Tender chicken in tomato cream sauce.', 18.00),
            (category_objs[1], 'Dal Makhani', 'Slow cooked black lentils.', 14.50),
            (category_objs[2], 'Gulab Jamun', 'Sweet milk dough balls in syrup.', 7.00),
            (category_objs[3], 'Mango Lassi', 'Sweet mango yogurt drink.', 5.50),
        ]

        for cat, name, desc, price in items:
            item, i_created = MenuItem.objects.get_or_create(
                category=cat,
                name=name,
                defaults={'description': desc, 'price': price}
            )
            if i_created:
                self.stdout.write(self.style.SUCCESS(f"Created Menu Item: {item.name}"))

        self.stdout.write(self.style.SUCCESS("Sample data creation complete."))
        # Show URLs to test
        for t in tables:
            self.stdout.write(self.style.WARNING(f"Test URL for Table {t.number}: /c/{restaurant.id}/{t.number}/"))
