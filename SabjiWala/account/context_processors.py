def notifications_context(request):
    if request.user.is_authenticated:
        unread = request.user.user_notifications.filter(is_read=False).count()
        return {"unread_notifications_count": unread}
    return {"unread_notifications_count": 0}
