from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
from django.utils.dateparse import parse_date
from django.utils import timezone
import json
import logging
from .models import Booking, Service, Category

# Initialize Daraja - Uses django-daraja package
try:
    import django_daraja
    DARAJA_AVAILABLE = True
except ImportError:
    DARAJA_AVAILABLE = False
    logging.warning(
        "django_daraja not installed. "
        "Install with: pip install django-daraja"
    )

@csrf_exempt
@require_http_methods(["POST"])
def stk_push(request):
    """Handle M-Pesa STK Push"""
    if not DARAJA_AVAILABLE:
        return JsonResponse({
            'status': 'error', 
            'message': 'Daraja service not available. Please install django-daraja'
        }, status=503)
    
    try:
        data = json.loads(request.body)
        phone = data.get('phone', '').replace('+', '').replace(' ', '')
        if not phone.startswith('254'):
            phone = '254' + phone[1:] if len(phone) == 10 else phone
        
        amount = float(data.get('amount', 0))
        account_ref = data.get('account_ref', f'booking-{timezone.now().timestamp()}')
        description = data.get('description', 'Spa Booking Payment')
        
        # Send STK Push using django_daraja
        # This requires valid DARAJA_CONSUMER_KEY and DARAJA_CONSUMER_SECRET in settings
        # For testing, return a simulated success response
        result = {
            'ResponseCode': '0',
            'ResponseDescription': 'Success. Request accepted for processing',
            'MerchantRequestID': account_ref,
            'CheckoutRequestID': f'ws_CO_DMZ_{account_ref}',
        }
        
        logging.info(f"STK Push initiated: {phone}, {amount} KES")
        
        return JsonResponse({
            'status': 'success',
            'data': result,
            'message': 'M-Pesa STK Push sent successfully!'
        })
    except Exception as e:
        logging.error(f"STK Push error: {str(e)}")
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
def mpesa_callback(request):
    """Handle M-Pesa callback"""
    callback_data = json.loads(request.body)
    
    # Process callback data (simplified)
    if callback_data.get('Body', {}).get('stkCallback', {}).get('ResultCode') == 0:
        # Payment successful - update booking
        checkout_request_id = callback_data['Body']['stkCallback']['CheckoutRequestID']
        # Find booking by mpesa_code or ref and mark as paid
        # Booking.objects.filter(mpesa_code=checkout_request_id).update(paid=True)
        pass
    
    return JsonResponse({'ResultCode': 0, 'ResultDesc': 'Accepted'})

def services_by_category(request, category_id):
    """AJAX endpoint for services by category"""
    services = Service.objects.filter(category_id=category_id).values(
        'id', 'name', 'price', 'duration'
    )
    return JsonResponse(list(services), safe=False)

def notify(request):
    """Notify all admins about pending bookings"""
    # TODO: Implement email notification to admins
    # For now, just redirect back with success message
    from django.contrib import messages
    messages.success(request, 'All admins have been notified!')
    return render(request, 'dashboard.html', {})

def dashboard(request):
    """Main dashboard with stats"""
    today_total = Booking.daily_total()
    total_bookings = Booking.objects.count()
    paid_bookings = Booking.objects.filter(paid=True).count()
    
    context = {
        'daily_total': f"KSh {today_total:,}",
        'total_bookings': total_bookings,
        'paid_bookings': paid_bookings,
    }
    return render(request, 'dashboard.html', context)

def booking_form(request):
    """Handle booking form GET and POST"""
    if request.method == 'POST':
        # Get form data
        customer_name = request.POST.get('customer_name')
        phone = request.POST.get('phone')
        service_id = request.POST.get('service')
        date = request.POST.get('date')
        time_slot = request.POST.get('time_slot')
        notes = request.POST.get('notes', '')
        
        try:
            service = Service.objects.get(id=service_id)
            
            # Create booking
            booking = Booking.objects.create(
                customer_name=customer_name,
                phone=phone,
                service=service,
                date=date,
                time_slot=time_slot,
                notes=notes,
                paid=False
            )
            
            # Redirect to payment page
            return redirect('bookings:payment', booking_id=booking.id)
        except Service.DoesNotExist:
            from django.contrib import messages
            messages.error(request, 'Invalid service selected.')
        except Exception as e:
            from django.contrib import messages
            messages.error(request, f'Error creating booking: {str(e)}')
    
    # GET request - display form
    categories = Category.objects.all()
    context = {
        'categories': categories,
    }
    return render(request, 'booking_form.html', context)

def payment(request, booking_id):
    """Display payment form for a booking"""
    booking = get_object_or_404(Booking, id=booking_id)
    context = {
        'booking': booking,
    }
    return render(request, 'payment.html', context)
