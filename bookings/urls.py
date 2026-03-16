from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('services/<int:category_id>/', views.services_by_category, name='services_by_category'),
    path('mpesa/stk-push/', views.stk_push, name='stk_push'),
    path('mpesa/callback/', views.mpesa_callback, name='mpesa_callback'),
    path('bookings/notify/', views.notify, name='notify'),
]
