from django.db import models
from django.core.validators import MinValueValidator
from django.db.models import Sum
from django.utils import timezone
from datetime import date

class Category(models.Model):
    SPA = 'SPA'
    SALON = 'SALON'
    BARBERSHOP = 'BARBERSHOP'
    
    CATEGORY_CHOICES = [
        (SPA, '💆 Spa'),
        (SALON, '💅 Salon'),
        (BARBERSHOP, '✂️ Barbershop'),
    ]
    
    name = models.CharField(max_length=10, choices=CATEGORY_CHOICES, unique=True)
    color = models.CharField(max_length=20, default='#a8e6cf')
    
    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.get_name_display()

class Service(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=0, validators=[MinValueValidator(100)])
    duration = models.CharField(max_length=20, default='60 mins')

    class Meta:
        verbose_name_plural = 'Services'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - KSh {self.price} ({self.category})"

class Booking(models.Model):
    customer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    date = models.DateField()
    time_slot = models.CharField(max_length=20, default='10:00 AM')
    mpesa_code = models.CharField(max_length=50, blank=True, null=True)
    paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def total_cost(self):
        return self.service.price

    @classmethod
    def daily_total(cls, target_date=None):
        if not target_date:
            target_date = date.today()
        total = cls.objects.filter(date=target_date, paid=True).aggregate(
            total=Sum('service__price')
        )['total'] or 0
        return total

    def __str__(self):
        return f"{self.customer_name} - {self.service.name} ({self.date})"
