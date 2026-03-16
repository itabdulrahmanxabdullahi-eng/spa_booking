#!/usr/bin/env python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spa_booking.settings')
django.setup()

from bookings.models import Category, Service, Booking

# Clear existing data
Category.objects.all().delete()
Service.objects.all().delete()
Booking.objects.all().delete()

# Create categories
cat1 = Category.objects.create(name='SPA', color='#a8e6cf')
cat2 = Category.objects.create(name='SALON', color='#ffd3b6')
cat3 = Category.objects.create(name='BARBERSHOP', color='#ffaaa5')

# Create services
Service.objects.create(category=cat1, name='Basic Massage', price=1500, duration='60 mins')
Service.objects.create(category=cat1, name='Hot Stone Massage', price=2500, duration='90 mins')
Service.objects.create(category=cat2, name='Hair Cut & Style', price=800, duration='45 mins')
Service.objects.create(category=cat2, name='Hair Color', price=2000, duration='120 mins')
Service.objects.create(category=cat3, name='Fade Haircut', price=500, duration='30 mins')
Service.objects.create(category=cat3, name='Full Grooming', price=1200, duration='60 mins')

print("✅ Database populated successfully!")
print(f"Categories: {Category.objects.count()}")
print(f"Services: {Service.objects.count()}")
print("\nServices by Category:")
for cat in Category.objects.all():
    services = Service.objects.filter(category=cat)
    print(f"  {cat.name}: {services.count()} services")
    for svc in services:
        print(f"    - {svc.name}: KSh {svc.price}")
