from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from .forms import CustomerRegistrationForm, SellerRegistrationForm, LoginForm,UserProfileForm
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from .models import UserNotification
from .notifications import send_user_notification
from membership.models import Membership, get_plan_prices_for_user_type, PLAN_DAYS, MEMBERSHIP_RATES

User = get_user_model()


def home(request):
    return render(request, "account/home.html")

def about(request):
    return render(request, 'account/about.html')

def contact(request):
    if request.method == 'POST':
        # Handle contact form submission (optional)
        messages.success(request, "Thank you for contacting us!")
        return redirect('contact')
    return render(request, 'account/contact.html')


def signup_choice(request):
    return render(request, "account/signup_choice.html")


def register_customer(request):
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()

            # Send welcome email
            subject = 'Welcome to SabjiWala App'
            message = f'Hi {user.full_name},\n\nThank you for registering at SabjiWala App!'
            from_email = settings.EMAIL_HOST_USER or 'noreply@sabjiwala.com'
            recipient_list = [user.email]

            try:
                if getattr(settings, "SEND_EMAIL_NOTIFICATIONS", True):
                    send_mail(subject, message, from_email, recipient_list, fail_silently=False)
            except Exception:
                # Don't block registration if email fails (e.g., SMTP auth issues).
                messages.warning(
                    request,
                    "Customer registered successfully, but we couldn't send the welcome email.",
                )

            messages.success(request, 'Customer registered successfully! Check your email.')
            return redirect('login')
    else:
        form = CustomerRegistrationForm()
    return render(request, 'account/register_customer.html', {'form': form})


def register_seller(request):
    if request.method == 'POST':
        form = SellerRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            # Send seller registration email
            try:
                if getattr(settings, "SEND_EMAIL_NOTIFICATIONS", True):
                    send_mail(
                        'Seller Registration Received',
                        f'Hi {user.full_name},\n\nYour seller registration has been received. We will verify your account shortly.',
                        settings.EMAIL_HOST_USER or 'noreply@sabjiwala.com',
                        [user.email],
                        fail_silently=False,
                    )
            except Exception:
                pass
            if getattr(form, '_upgraded_from_customer', False):
                messages.success(
                    request,
                    'We found your customer account and upgraded it to seller. Please wait for verification.',
                )
            else:
                messages.success(request, 'Seller registered successfully! Please wait for verification.')
            return redirect('login')
    else:
        form = SellerRegistrationForm()
    return render(request, 'account/register_seller.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            if user is not None:
                auth_login(request, user)
                send_user_notification(
                    user.id,
                    "Login Successful",
                    "You are now logged in to SabjiWala.",
                )
                # Send login email
                try:
                    if getattr(settings, "SEND_EMAIL_NOTIFICATIONS", True):
                        cooldown_hours = getattr(settings, "LOGIN_EMAIL_COOLDOWN_HOURS", 24)
                        now = timezone.now()
                        last_sent = user.last_login_email_sent_at
                        if not last_sent or (now - last_sent).total_seconds() >= cooldown_hours * 3600:
                            send_mail(
                                subject='Security Alert - New Login to Your SabjiWala Account',
                                message=(
                                    f"Dear {user.full_name},\n\n"
                                    f"This is a security notification to inform you that your SabjiWala account was recently accessed successfully.\n\n"
                                    f"If this login was made by you, you can safely ignore this email.\n"
                                    f"If you suspect unauthorized access, please change your password immediately and reach out to our support team.\n\n"
                                    f"Regards,\n"
                                    f"SabjiWala Support Team"
                                ),
                                from_email=settings.EMAIL_HOST_USER or 'noreply@sabjiwala.com',
                                recipient_list=[user.email],
                                fail_silently=False,
                            )
                            user.last_login_email_sent_at = now
                            user.save(update_fields=["last_login_email_sent_at"])
                except Exception:
                    pass

                if user.user_type == 'customer':
                    return redirect('customer_dashboard')   # clean redirect

                elif user.user_type == 'seller':
                    return redirect('seller_dashboard')     # clean redirect

                return redirect('home')
            else:
                messages.error(request, "Invalid credentials")
    else:
        form = LoginForm()
    return render(request, 'account/login.html', {'form': form})


def logout_view(request):
    auth_logout(request)
    return redirect('home')

def customer_dashboard(request):
    membership = getattr(request.user, 'membership', None)
    plan_prices = get_plan_prices_for_user_type(request.user.user_type)
    return render(request, 'account/customer_dashboard.html', {
        'membership': membership,
        'plan_prices': plan_prices,
    })

def seller_dashboard(request):
    membership = getattr(request.user, 'membership', None)
    plan_prices = get_plan_prices_for_user_type(request.user.user_type)
    return render(request, 'account/seller_dashboard.html', {
        'membership': membership,
        'plan_prices': plan_prices,
    })

@login_required
def activate_membership(request):
    if request.method != 'POST':
        return redirect('home')
    if not request.user.is_staff:
        messages.error(request, "Please complete payment to activate your membership.")
        return redirect('membership')
    membership = getattr(request.user, 'membership', None)
    if membership is None:
        membership = Membership.objects.create(user=request.user)
    plan = (request.POST.get('plan') or 'day').lower()
    if plan not in PLAN_DAYS:
        plan = 'day'
    daily_rate = MEMBERSHIP_RATES.get(request.user.user_type, 0)
    # Prevent downgrade while active
    if membership.status == 'active' and membership.plan in PLAN_DAYS:
        if PLAN_DAYS[plan] < PLAN_DAYS[membership.plan]:
            messages.error(request, "You cannot downgrade while your membership is active.")
            return redirect('seller_dashboard' if request.user.user_type == 'seller' else 'customer_dashboard')
    membership.plan = plan
    membership.price = daily_rate * PLAN_DAYS[plan]
    membership.daily_rate = daily_rate
    membership.status = 'active'
    membership.start_date = timezone.localdate()
    membership.end_date = timezone.localdate() + timezone.timedelta(days=PLAN_DAYS[plan] - 1)
    membership.save()
    messages.success(request, "Membership activated successfully.")
    if request.user.user_type == 'seller':
        return redirect('seller_dashboard')
    return redirect('customer_dashboard')


@login_required
def user_profile(request):
    user = request.user
    return render(request, "account/profile.html", {"user": user})

@login_required
def edit_profile(request):
    user = request.user
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            send_user_notification(
                user.id,
                "Profile Updated",
                "Your profile details were updated successfully.",
            )
            # Send profile update email
            try:
                if getattr(settings, "SEND_EMAIL_NOTIFICATIONS", True):
                    send_mail(
                        'Profile Updated',
                        f'Hi {user.full_name},\n\nYour SabjiWala profile details were updated.',
                        settings.EMAIL_HOST_USER or 'noreply@sabjiwala.com',
                        [user.email],
                        fail_silently=False,
                    )
            except Exception:
                pass
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=user)
    
    return render(request, 'account/edit_profile.html', {'form': form})


@login_required
def notifications_page(request):
    notifications = UserNotification.objects.filter(user=request.user)[:50]
    return render(
        request,
        "account/notificatins.html",
        {"notifications": notifications},
    )


@login_required
def mark_notifications_read(request):
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)
    UserNotification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return JsonResponse({"status": "success"})
