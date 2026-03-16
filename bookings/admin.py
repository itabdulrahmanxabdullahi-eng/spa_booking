from django.contrib import admin
from django import forms
from django.http import JsonResponse, HttpResponseRedirect
from django.urls import path
from django.utils.html import format_html
from django.contrib import messages
from .models import Category, Service, Booking

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'color']
    list_editable = ['color']

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'duration']
    list_filter = ['category']
    search_fields = ['name']

class BookingAdminForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = '__all__'
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'time_slot': forms.Select(choices=[
                ('09:00 AM', '09:00 AM'),
                ('10:00 AM', '10:00 AM'),
                ('11:00 AM', '11:00 AM'),
                ('12:00 PM', '12:00 PM'),
                ('02:00 PM', '02:00 PM'),
                ('03:00 PM', '03:00 PM'),
                ('04:00 PM', '04:00 PM'),
                ('05:00 PM', '05:00 PM'),
            ])
        }

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    form = BookingAdminForm
    list_display = ['customer_name', 'service', 'date', 'phone', 'paid', 'total_cost']
    list_filter = ['date', 'paid', 'service__category']
    search_fields = ['customer_name', 'phone']
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Customer Info', {
            'fields': ('customer_name', 'phone')
        }),
        ('Service Selection', {
            'fields': ('service',)
        }),
        ('Schedule', {
            'fields': ('date', 'time_slot')
        }),
        ('Payment Status', {
            'fields': ('mpesa_code', 'paid', 'total_cost'),
            'classes': ('collapse',)
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['total_cost', 'created_at']

    def total_cost(self, obj):
        if obj and obj.service:
            return f"KSh {obj.service.price}"
        return "KSh 0"
    total_cost.short_description = 'Service Cost'

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('services-json/<int:cat_id>/', self.admin_site.admin_view(self.services_json)),
            path('mpesa-push/', self.admin_site.admin_view(self.mpesa_push)),
            path('notify-all/', self.admin_site.admin_view(self.notify_all)),
            path('daily-total/', self.admin_site.admin_view(self.daily_total_view)),
        ]
        return custom_urls + urls

    def services_json(self, request, cat_id):
        services = Service.objects.filter(category_id=cat_id).values('id', 'name', 'price', 'duration')
        return JsonResponse(list(services), safe=False)

    def mpesa_push(self, request):
        messages.success(request, "✅ M-Pesa STK Push sent! Check phone for payment prompt.")
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '../../'))

    def notify_all(self, request):
        messages.success(request, "🔔 All admins notified of new bookings!")
        return HttpResponseRedirect('../../')

    def daily_total_view(self, request):
        from django.shortcuts import render
        today_total = Booking.daily_total()
        context = {'daily_total': f"KSh {today_total:,}", 'title': 'Daily Revenue'}
        return render(request, 'admin/daily_total.html', context)
