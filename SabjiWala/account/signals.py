from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import CustomUser
from membership.models import Membership, MEMBERSHIP_RATES


@receiver(post_save, sender=CustomUser)
def ensure_membership(sender, instance, created, **kwargs):
    rate = MEMBERSHIP_RATES.get(instance.user_type, 0)
    if created:
        Membership.objects.create(user=instance, daily_rate=rate)
        return

    # Keep rate in sync when user_type changes (e.g., customer -> seller).
    Membership.objects.update_or_create(
        user=instance,
        defaults={"daily_rate": rate},
    )
