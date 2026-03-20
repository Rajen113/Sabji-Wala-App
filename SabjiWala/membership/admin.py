from django.contrib import admin
from .models import Membership


@admin.action(description="Activate membership")
def activate_membership(modeladmin, request, queryset):
    queryset.update(status="active")


@admin.action(description="Deactivate membership")
def deactivate_membership(modeladmin, request, queryset):
    queryset.update(status="inactive")


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "status", "daily_rate", "start_date", "end_date", "updated_at")
    list_filter = ("status",)
    search_fields = ("user__email", "user__full_name")
    actions = [activate_membership, deactivate_membership]
