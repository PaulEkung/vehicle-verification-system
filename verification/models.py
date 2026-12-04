from django.db import models


class VehicleRecord(models.Model):
    """
    Simulated DMV/registration database.
    In the original project this was a 'dummy dataset' of license and
    registration details -- here it's just a normal Django model, which
    also gives you the admin panel for free.
    """

    plate_number = models.CharField(max_length=20, unique=True, db_index=True)
    owner_name = models.CharField(max_length=120)
    license_number = models.CharField(max_length=30)
    vehicle_make = models.CharField(max_length=60, blank=True)
    vehicle_model = models.CharField(max_length=60, blank=True)
    registration_expiry = models.DateField()
    license_expiry = models.DateField()

    def __str__(self):
        return f"{self.plate_number} - {self.owner_name}"

    class Meta:
        ordering = ["plate_number"]


class VerificationLog(models.Model):
    """
    Every time an image is processed, we keep a record of what was
    detected and what the outcome was. Mirrors the 'evaluation results'
    table in the original project's report.
    """

    STATUS_CHOICES = [
        ("VALID", "Valid - all documents current"),
        ("EXPIRED_LICENSE", "License expired"),
        ("EXPIRED_REGISTRATION", "Registration expired"),
        ("EXPIRED_BOTH", "License and registration expired"),
        ("NOT_FOUND", "Plate not found in database"),
        ("NO_PLATE_DETECTED", "No plate detected in image"),
    ]

    uploaded_image = models.ImageField(upload_to="uploads/")
    detected_plate_text = models.CharField(max_length=20, blank=True)
    matched_record = models.ForeignKey(
        VehicleRecord, null=True, blank=True, on_delete=models.SET_NULL
    )
    status = models.CharField(max_length=30, choices=STATUS_CHOICES)
    processing_time_seconds = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.detected_plate_text or 'no plate'} -> {self.status}"

    class Meta:
        ordering = ["-created_at"]
