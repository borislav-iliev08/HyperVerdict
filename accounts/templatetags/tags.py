from django import template
from django.core.exceptions import ObjectDoesNotExist

from reviews.models import Review

register = template.Library()


@register.simple_tag
def user_group_is_client(user) -> bool:
    return user.groups.filter(name='Clients').exists()


@register.simple_tag
def user_registered_at(profile, time_format='%Y-%m-%d %H:%M:%S'):
    return profile.created_at.strftime(time_format)




@register.simple_tag
def has_review(listing, user):
    if not listing or not user or not getattr(user, 'is_authenticated', False):
        return False
    try:
        profile = user.profile
    except ObjectDoesNotExist:
        return False
    return Review.objects.filter(experts_listing=listing, author=profile).exists()