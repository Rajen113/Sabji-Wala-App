from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import UserNotification


def send_user_notification(user_id, title, message):
    notification = UserNotification.objects.create(
        user_id=user_id,
        title=title,
        message=message,
    )

    channel_layer = get_channel_layer()
    if channel_layer:
        async_to_sync(channel_layer.group_send)(
            f"notifications_{user_id}",
            {
                "type": "notify",
                "title": title,
                "message": message,
                "notification_id": notification.id,
            },
        )

    return notification
