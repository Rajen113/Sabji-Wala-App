def notifications_context(request):
    if request.user.is_authenticated:
        unread = request.user.user_notifications.filter(is_read=False).count()
        membership = getattr(request.user, "membership", None)
        return {
            "unread_notifications_count": unread,
            "membership_active": membership.is_active() if membership else False,
            "membership_daily_rate": membership.daily_rate if membership else None,
        }
    return {
        "unread_notifications_count": 0,
        "membership_active": False,
        "membership_daily_rate": None,
    }
