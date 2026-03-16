#!/usr/bin/env python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spa_booking.settings')
django.setup()

from bookings.models import Category, Service

print("✅ Categories in database:")
for cat in Category.objects.all():
    print(f"  ID: {cat.id}, Name: {cat.name}")

print("\n✅ Services in database:")
for svc in Service.objects.all():
    print(f"  ID: {svc.id}, Name: {svc.name}, Category ID: {svc.category_id}, Price: {svc.price}")

print("\n✅ Services for Category 1:")
for svc in Service.objects.filter(category_id=1):
    print(f"  {svc.name} - KSh {svc.price}")
