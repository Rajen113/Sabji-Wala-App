import stripe
from django.conf import settings
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from .models import Payment
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
import logging

# Set up logging
logger = logging.getLogger(__name__)

stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
def payment_page(request):
    return render(request, 'payment/payment.html', {'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY})

@csrf_exempt
@login_required
def create_checkout_session(request):
    import json
    data = json.loads(request.body)
    plan = data.get('plan')
    price = int(data.get('price', 50)) * 100  # Convert to paise

    domain_url = request.build_absolute_uri('/')[:-1]
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'inr',
                    'unit_amount': price,
                    'product_data': {
                        'name': f"SabjiWala {plan.title()} Membership",
                    },
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=domain_url + '/payment/success/',
            cancel_url=domain_url + '/payment/cancel/',
        )
        return JsonResponse({'id': checkout_session.id})
    except Exception as e:
        return JsonResponse({'error': str(e)})

@login_required
def payment_success(request):
    # Get session_id from URL parameter if available
    session_id = request.GET.get('session_id')

    if session_id:
        try:
            # Retrieve the session from Stripe to verify payment
            session = stripe.checkout.Session.retrieve(session_id)

            # Check if payment was successful
            if session.payment_status == 'paid':
                # Check if payment already exists
                existing_payment = Payment.objects.filter(
                    stripe_payment_id=session.payment_intent,
                    user=request.user
                ).first()

                if not existing_payment:
                    # Create payment record
                    Payment.objects.create(
                        user=request.user,
                        stripe_payment_id=session.payment_intent,
                        amount=session.amount_total,
                        status='Paid'
                    )
                    logger.info(f"Payment record created for user {request.user.id}, session {session_id}")
                else:
                    logger.info(f"Payment record already exists for user {request.user.id}, session {session_id}")

                return render(request, 'payment/success.html', {
                    'payment_id': session.payment_intent,
                    'amount': session.amount_total / 100  # Convert from paise to rupees
                })
            else:
                logger.warning(f"Payment not completed for session {session_id}")
                return render(request, 'payment/cancel.html', {'error': 'Payment not completed'})

        except stripe.error.StripeError as e:
            logger.error(f"Stripe error verifying payment for session {session_id}: {str(e)}")
            return render(request, 'payment/cancel.html', {'error': 'Payment verification failed'})
        except Exception as e:
            logger.error(f"Error verifying payment for session {session_id}: {str(e)}")
            return render(request, 'payment/cancel.html', {'error': 'Payment verification failed'})

    # If no session_id, just show success page
    return render(request, 'payment/success.html')

@login_required
def payment_cancel(request):
    return render(request, 'payment/cancel.html')

@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
        logger.info(f"Webhook received: {event['type']}")
    except ValueError as e:
        logger.error(f"Invalid payload: {str(e)}")
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        logger.error(f"Invalid signature: {str(e)}")
        return HttpResponse(status=400)

    # Handle the checkout.session.completed event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']

        try:
            # Get user ID from client_reference_id or metadata
            user_id = session.get('client_reference_id') or session.get('metadata', {}).get('user_id')

            if not user_id:
                logger.error("No user_id found in session data")
                return HttpResponse(status=400)

            # Get payment details from session
            payment_intent_id = session.get('payment_intent')
            amount_total = session.get('amount_total')

            if not payment_intent_id or not amount_total:
                logger.error(f"Missing payment data: payment_intent={payment_intent_id}, amount_total={amount_total}")
                return HttpResponse(status=400)

            # Check if payment already exists
            existing_payment = Payment.objects.filter(
                stripe_payment_id=payment_intent_id,
                user_id=user_id
            ).first()

            if existing_payment:
                logger.info(f"Payment already exists for user {user_id}, payment {payment_intent_id}")
                return HttpResponse(status=200)

            # Create payment record
            from django.contrib.auth import get_user_model
            User = get_user_model()

            try:
                user = User.objects.get(id=user_id)
                Payment.objects.create(
                    user=user,
                    stripe_payment_id=payment_intent_id,
                    amount=amount_total,
                    status='Paid'
                )
                logger.info(f"Payment record created for user {user_id}, payment {payment_intent_id}, amount {amount_total}")
            except User.DoesNotExist:
                logger.error(f"User {user_id} not found")
                return HttpResponse(status=400)
            except Exception as e:
                logger.error(f"Error creating payment record: {str(e)}")
                return HttpResponse(status=500)

        except Exception as e:
            logger.error(f"Error processing webhook: {str(e)}")
            return HttpResponse(status=500)

    return HttpResponse(status=200)
