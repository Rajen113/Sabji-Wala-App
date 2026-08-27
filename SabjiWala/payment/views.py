import stripe
from django.conf import settings
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from .models import Payment
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
import logging
from datetime import timedelta
from django.utils import timezone
from membership.models import Membership, get_plan_prices_for_user_type, PLAN_DAYS, MEMBERSHIP_RATES
from account.notifications import send_user_notification
from django.db import IntegrityError, transaction
from django.core.mail import send_mail

# Set up logging
logger = logging.getLogger(__name__)

stripe.api_key = settings.STRIPE_SECRET_KEY
PLAN_DURATIONS = {
    'day': timedelta(days=1),
    'month': timedelta(days=30),
    'year': timedelta(days=365),
}


def activate_membership_for_user(user, plan, amount_in_paise):
    if plan not in PLAN_DURATIONS:
        return None

    now = timezone.now()
    Membership.objects.filter(user=user, status="active").update(status="inactive")
    membership, _ = Membership.objects.get_or_create(user=user)
    membership.plan = plan
    membership.price = amount_in_paise // 100
    membership.daily_rate = MEMBERSHIP_RATES.get(user.user_type, 0)
    membership.status = "active"
    membership.start_date = now.date()
    membership.end_date = (now + PLAN_DURATIONS[plan]).date()
    membership.save()
    send_user_notification(
        user.id,
        "Membership Activated",
        f"Your {'yearly' if plan == 'year' else plan} membership is active now.",
    )
    try:
        if getattr(settings, "SEND_EMAIL_NOTIFICATIONS", True):
            send_mail(
                "Membership Activated",
                f"Hi {user.full_name},\n\nYour {'yearly' if plan == 'year' else plan} membership is now active.",
                settings.EMAIL_HOST_USER or 'noreply@sabjiwala.com',
                [user.email],
                fail_silently=False,
            )
    except Exception:
        pass
    return membership

@login_required
def payment_page(request):
    plan_prices = get_plan_prices_for_user_type(request.user.user_type)
    credit = 0
    blocked_yearly = False
    membership = getattr(request.user, 'membership', None)
    today = timezone.localdate()
    if membership and membership.status == 'active' and membership.plan in PLAN_DAYS:
        if membership.plan == 'year' and membership.end_date and membership.end_date >= today:
            blocked_yearly = True
        total_days = PLAN_DAYS[membership.plan]
        remaining_days = max(0, (membership.end_date - today).days + 1) if membership.end_date else 0
        if remaining_days > 0 and total_days > 0:
            per_day = membership.price / total_days
            credit = int(per_day * remaining_days)

    context = {
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
        'prices': plan_prices,
        'credit': credit,
        'blocked_yearly': blocked_yearly,
        'membership': membership,
        'plan_days': PLAN_DAYS,
    }
    return render(request, 'payment/payment.html', context)

@login_required
def create_checkout_session(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    if not settings.STRIPE_SECRET_KEY or not settings.STRIPE_PUBLISHABLE_KEY:
        logger.error("Stripe keys are not configured")
        return JsonResponse({'error': 'Payment is not configured'}, status=500)

    try:
        data = json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid request payload'}, status=400)

    plan = (data.get('plan') or 'day').lower()
    if plan not in PLAN_DURATIONS:
        return JsonResponse({'error': 'Invalid plan selected'}, status=400)

    plan_prices = get_plan_prices_for_user_type(request.user.user_type)
    target_price = plan_prices[plan]

    # Handle upgrade credit and block downgrade while active
    membership = getattr(request.user, 'membership', None)
    today = timezone.localdate()
    if membership and membership.status == 'active' and membership.plan in PLAN_DAYS:
        if membership.plan == 'year' and membership.end_date and membership.end_date >= today:
            return JsonResponse({'error': 'Yearly membership is active. You cannot purchase another plan.'}, status=400)
        if PLAN_DAYS[plan] < PLAN_DAYS[membership.plan]:
            return JsonResponse({'error': 'Cannot downgrade while membership is active'}, status=400)
        if PLAN_DAYS[plan] > PLAN_DAYS[membership.plan] and membership.end_date and membership.end_date >= today:
            total_days = PLAN_DAYS[membership.plan]
            remaining_days = (membership.end_date - today).days + 1
            if remaining_days > 0 and total_days > 0:
                per_day = membership.price / total_days
                credit = int(round(remaining_days * per_day))
                target_price = max(0, target_price - credit)

    price = target_price * 100  # Convert to paise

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
            success_url=domain_url + '/payment/success/?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=domain_url + '/payment/cancel/',
            client_reference_id=str(request.user.id),
            metadata={'user_id': str(request.user.id), 'plan': plan},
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
                session_user_id = session.client_reference_id or (session.metadata or {}).get('user_id')
                if str(session_user_id) != str(request.user.id):
                    logger.warning(
                        "Session user mismatch: session_user_id=%s request_user_id=%s",
                        session_user_id,
                        request.user.id,
                    )
                    return render(request, 'payment/cancel.html', {'error': 'Payment verification failed'})

                # Check if payment already exists
                existing_payment = Payment.objects.filter(
                    stripe_payment_id=session.payment_intent,
                    user=request.user
                ).first()

                if not existing_payment:
                    # Create payment record
                    plan = (session.metadata or {}).get('plan', 'day')
                    membership = activate_membership_for_user(
                        request.user,
                        plan,
                        session.amount_total,
                    )
                    try:
                        with transaction.atomic():
                            Payment.objects.create(
                                user=request.user,
                                stripe_payment_id=session.payment_intent,
                                amount=session.amount_total,
                                status='Paid',
                            )
                    except IntegrityError:
                        logger.info(
                            "Payment record already exists for user %s, payment %s",
                            request.user.id,
                            session.payment_intent,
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

            from django.contrib.auth import get_user_model
            User = get_user_model()

            try:
                user = User.objects.get(id=user_id)
                plan = (session.get('metadata') or {}).get('plan', 'day')
                membership = activate_membership_for_user(user, plan, amount_total)
                try:
                    with transaction.atomic():
                        Payment.objects.create(
                            user=user,
                            stripe_payment_id=payment_intent_id,
                            amount=amount_total,
                            status='Paid'
                        )
                except IntegrityError:
                    logger.info(
                        "Payment already exists for user %s, payment %s",
                        user_id,
                        payment_intent_id,
                    )
                    return HttpResponse(status=200)
                logger.info(
                    f"Payment record created for user {user_id}, payment {payment_intent_id}, amount {amount_total}"
                )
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
