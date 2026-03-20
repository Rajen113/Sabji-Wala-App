from django.utils import timezone
from membership.models import Membership


class MembershipExpiryMiddleware:
    """
    Soft enforcement: mark memberships inactive once they expire.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user and user.is_authenticated:
            membership = getattr(user, "membership", None)
            if membership and membership.status == "active" and membership.end_date:
                today = timezone.localdate()
                if membership.end_date < today:
                    membership.status = "inactive"
                    membership.save(update_fields=["status", "updated_at"])
        return self.get_response(request)
