from django.contrib import admin
from experts.models import ExpertsListing


@admin.register(ExpertsListing)
class ExpertsListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'profile', 'city', 'is_verified')
    list_editable = ('is_verified',)
    list_filter = ('is_verified',)
    search_fields = ('title', 'city', 'profile__user__first_name', 'profile__user__last_name')
