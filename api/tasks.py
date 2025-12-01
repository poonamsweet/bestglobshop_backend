# backend/api/tasks.py
from celery import shared_task
from django.core.mail import send_mail
from .models import BulkImageUpload, BulkImageUploadItem, CatalogUpload
from api.models import ProductImage  # adjust path
from api.image_validators import validate_image_file
from django.core.files.base import ContentFile
from django.conf import settings
from .serializers import ProductCreateSerializer
from django.core.files.storage import default_storage
import re
import csv
import io
from .models import CatalogUpload
import uuid
from io import StringIO
import csv, re, uuid
from io import StringIO
from django.db import transaction
from .models import *
from .serializers import ProductCreateSerializer



@shared_task
def send_admin_email(subject, message, from_email, recipient_list):
    send_mail(subject, message, from_email, recipient_list)





# Optional Celery import
try:
    from celery import shared_task
    CELERY_AVAILABLE = True
except Exception:
    CELERY_AVAILABLE = False

def _process_item(item: BulkImageUploadItem):
    """
    Process a single BulkImageUploadItem (validate and create ProductImage if valid).
    """
    # open stored_file
    try:
        f = item.stored_file
        f.open()
        ok, reason, meta = validate_image_file(f)
        if ok:
            # create ProductImage record
            product_img = ProductImage.objects.create(image=item.stored_file)
            item.product_image = product_img
            item.status = "VALID"
            item.reason = None
        else:
            item.status = "INVALID"
            item.reason = reason
        item.save()
        return True
    except Exception as e:
        item.status = "INVALID"
        item.reason = str(e)
        item.save()
        return False

def process_bulk_upload_sync(upload_id):
    """
    Synchronous processor (fallback)
    """
    upload = BulkImageUpload.objects.get(upload_id=upload_id)
    items = upload.items.all()
    total = items.count()
    processed = 0
    for item in items:
        _process_item(item)
        processed += 1
        upload.processed_files = processed
        upload.save()
    upload.status = "COMPLETED"
    upload.result = {
        "total": total,
        "processed": processed,
        "valid_count": items.filter(status="VALID").count(),
        "invalid_count": items.filter(status="INVALID").count(),
    }
    upload.save()

    # return plain dict (safe for Celery)
    return {
        "upload_id": str(upload.upload_id),
        "status": upload.status,
        "valid_count": upload.items.filter(status="VALID").count(),
        "invalid_count": upload.items.filter(status="INVALID").count(),
    }


if CELERY_AVAILABLE:
    @shared_task
    def process_bulk_upload_task(upload_id):
        return process_bulk_upload_sync(upload_id)








def parse_boolean(value):
    """Convert CSV boolean values to Python booleans."""
    if value is None:
        return False
    return str(value).strip().lower() in ["true", "1", "yes"]


def parse_m2m_ids(value, separator="|"):
    """Convert `1|2|3` into [1, 2, 3]."""
    if not value:
        return []
    return [int(v.strip()) for v in str(value).split(separator) if v.strip().isdigit()]




@shared_task
def process_bulk_catalog(upload_id):
    try:
        upload = CatalogUpload.objects.get(id=upload_id)
        upload.qc_status = "in_progress"
        upload.save()

        created_count, errors = 0, []

        with upload.file.open("rb") as f:
            content = f.read()

        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            text = content.decode("latin-1")

        csv_file = StringIO(text)
        reader = csv.DictReader(csv_file, skipinitialspace=True)

        for row_num, row in enumerate(reader, start=2):
            # clean, validate, save product here (same logic as earlier)
            ...
        
        upload.rows = created_count + len(errors)
        upload.qc_status = "pass" if not errors else "error"
        upload.save()

        return {"created": created_count, "errors": errors}

    except Exception as e:
        return {"error": f"Processing error: {str(e)}"}
