"""
Helper to create and push a notification to a user via WebSocket + DB.
Usage:
    from apps.notifications.utils import push_notification
    push_notification(user, 'resume_done', 'Resume Ready!', 'Your score is 92/100.', '/resume/5/')
"""
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .models import Notification


def push_notification(user, notif_type: str, title: str, message: str, link: str = ''):
    """Create DB notification and push via WebSocket."""
    notif = Notification.objects.create(
        user=user,
        type=notif_type,
        title=title,
        message=message,
        link=link,
    )

    channel_layer = get_channel_layer()
    group_name    = f'notifications_{user.id}'

    async_to_sync(channel_layer.group_send)(group_name, {
        'type':       'notification_message',
        'id':         notif.id,
        'notif_type': notif.type,
        'title':      notif.title,
        'message':    notif.message,
        'link':       notif.link,
    })

    return notif