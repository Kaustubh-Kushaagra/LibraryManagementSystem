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


def send_notification_email(notification):
    """Email a notification to its user. Never raises: a mail problem
    must not break the library action that created the notification."""
    user = notification.user

    if not user.email:
        return False

    context = {
        "user": user,
        "notification": notification,
        "login_link": build_login_link(notification.link),
        "site_url": settings.SITE_URL,
    }

    try:
        email = EmailMultiAlternatives(
            subject=f"MVTC Library - {notification.title}",
            body=render_to_string("emails/notification.txt", context),
            to=[user.email],
        )
        email.attach_alternative(
            render_to_string("emails/notification.html", context),
            "text/html",
        )
        email.send()
        return True
    except Exception:
        logger.exception("Could not send notification email to %s", user.email)
        return False


def create_notification(user, title, message, link=""):
    notification = Notification.objects.create(
        user=user,
        title=title,
        message=message,
        link=link,
    )

    send_notification_email(notification)

    return notification