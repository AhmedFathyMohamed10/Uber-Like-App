from .models import Notification


def create_notification(user, type_, title, body, data=None):
    if user is None:
        return
    notification = Notification.objects.create(
        user=user,
        type=type_,
        title=title,
        body=body,
        data=data or {},
    )
    _send_push_mock(user, title, body, data)
    return notification


def _send_push_mock(user, title, body, data):
    print(f"[FCM MOCK] Push to {user.email}: {title} - {body}")


def mark_as_read(notification_id, user):
    return Notification.objects.filter(id=notification_id, user=user).update(is_read=True)


def mark_all_read(user):
    return Notification.objects.filter(user=user, is_read=False).update(is_read=True)


def get_notifications(user):
    return Notification.objects.filter(user=user)
