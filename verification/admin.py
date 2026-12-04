from django.contrib import admin
from .models import VehicleRecord, VerificationLog


@admin.register(VehicleRecord)
class VehicleRecordAdmin(admin.ModelAdmin):
    list_display = (
        "plate_number",
        "owner_name",
        "license_number",
        "registration_expiry",
        "license_expiry",
    )
    search_fields = ("plate_number", "owner_name", "license_number")


@admin.register(VerificationLog)
class VerificationLogAdmin(admin.ModelAdmin):
    list_display = ("detected_plate_text", "status", "processing_time_seconds", "created_at")
    list_filter = ("status",)
    readonly_fields = ("created_at",)
