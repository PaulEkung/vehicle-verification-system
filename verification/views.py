from django.shortcuts import render, redirect, get_object_or_404

from .forms import ImageUploadForm
from .models import VerificationLog
from .utils import process_image


def upload_view(request):
    if request.method == "POST":
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            # Save the log first so we get a real file path on disk to run CV on.
            log = VerificationLog.objects.create(uploaded_image=form.cleaned_data["image"])

            result = process_image(log.uploaded_image.path)

            log.detected_plate_text = result["detected_plate_text"]
            log.status = result["status"]
            log.matched_record = result["matched_record"]
            log.processing_time_seconds = result["processing_time_seconds"]
            log.save()

            return redirect("verification-result", pk=log.pk)
    else:
        form = ImageUploadForm()

    recent_logs = VerificationLog.objects.all()[:10]
    return render(request, "verification/upload.html", {"form": form, "recent_logs": recent_logs})


def result_view(request, pk):
    log = get_object_or_404(VerificationLog, pk=pk)
    return render(request, "verification/result.html", {"log": log})
