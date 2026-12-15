import logging
from urllib.parse import quote

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

from .models import Notification

logger = logging.getLogger(__name__)


def build_login_link(link=""):
    """Login URL that sends the user to `link` after signing in."""
    base = settings.SITE_URL.rstrip("/")
    login_url = f"{base}/login/"
    if link:
        login_url += "?next=" + quote(link, safe="/")
    return login_url


def send_notification_email(notification, to=None, recipient_name=None):
    """Email a notification. Goes to the notification's user unless `to`
    is given. Never raises: a mail problem must not break the library
    action that created the notification."""
    user = notification.user
    to = to or user.email

    if not to:
        return False

    context = {
        "user": user,
        "recipient_name": recipient_name
        or user.get_full_name()
        or user.username,
        "notification": notification,
        "login_link": build_login_link(notification.link),
        "site_url": settings.SITE_URL,
    }

    try:
        email = EmailMultiAlternatives(
            subject=f"MVTC Library - {notification.title}",
            body=render_to_string("emails/notification.txt", context),
            to=[to],
        )
        email.attach_alternative(
            render_to_string("emails/notification.html", context),
            "text/html",
        )
        email.send()
        return True
    except Exception:
        logger.exception("Could not send notification email to %s", to)
        return False


def create_notification(user, title, message, link="", send_email=True):
    notification = Notification.objects.create(
        user=user,
        title=title,
        message=message,
        link=link,
    )

    if send_email:
        send_notification_email(notification)

    return notification


def email_library_staff(user, title, message, link=""):
    """Send ONE email about a staff-facing event to the single library
    address (LIBRARY_NOTIFY_EMAIL), instead of one email per staff member.
    `user` is only used to build the notification object, which is not saved."""
    to = settings.LIBRARY_NOTIFY_EMAIL

    if not to:
        return False

    notification = Notification(user=user, title=title, message=message, link=link)
    return send_notification_email(notification, to=to, recipient_name="Librarian")