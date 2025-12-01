from django.db.models.signals import pre_save, post_delete, post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import *
###### AUCTION PRODUCT ######
# --------------------- AuctionProduct Signal ---------------------#
@receiver(pre_save, sender=AuctionProduct)
def auction_product_status_change(sender, instance, **kwargs):
    if not instance.pk:
        return  # skip if new instance (only on update)
    old_instance = AuctionProduct.objects.get(pk=instance.pk)
    seller = instance.vendor.user
    # vendor = request.user.vendor_profile
    full_name = f"{seller.first_name} {seller.last_name}".strip()
    # Approved case
    if not old_instance.is_approved and instance.is_approved:
        print("Signal triggered: Product approved") 
        send_mail(
            subject='[Approved] Your Auction Product Has Been Approved',
            message=f'''Dear {full_name},
                        Your product "{instance.name}" has been approved by the admin and is now live on the platform.
                        Regards,
                        BestGlobeShop Team''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[seller.email],
            fail_silently=False
        )
        Notification.objects.create(
            user=seller,
            message=f'Your product "{instance.name}" has been approved.'
        )
    # Denied case
    if not old_instance.deny and instance.deny:
        send_mail(
            subject='[Denied] Your Auction Product Has Been Rejected',
            message=f'''Dear {full_name},
                    Your product "{instance.name}" has been denied by the admin.
                    Reason: {instance.reason or "No reason provided."}

                    Regards,
                    BestGlobeShop Team
                    ''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[seller.email],
            fail_silently=False
        )
        Notification.objects.create(
            user=seller,
            message=f'Your product "{instance.name}" has been denied.',
            reason=instance.reason  # Save reason in the notification
        )

###### ADMIN APPROVAL FOR  CREATION OLD, NEW, GROCERY, MEDICINE PRODUCT ######
def handle_product_status_change(sender, instance, model_name):
    if not instance.pk:
        return  # Skip new instances
    try:
        old_instance = sender.objects.get(pk=instance.pk)
    except sender.DoesNotExist:
        return
    seller = instance.vendor.user
    full_name = f"{seller.first_name} {seller.last_name}".strip()
    if not old_instance.is_approved and instance.is_approved:
        send_mail(
            subject=f'[Approved] Your {model_name} Product Has Been Approved',
            message=f'''Dear {full_name},
                    Your product "{instance.name}" has been approved by the admin and is now live on the platform.
                    Regards,
                    BestGlobeShop Team''',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[seller.email],
                    fail_silently=False
        )
        Notification.objects.create(
            user=seller,
            message=f'Your product "{instance.name}" has been approved.'
        )

    if not old_instance.deny and instance.deny:
        send_mail(
            subject=f'[Denied] Your {model_name} Product Has Been Rejected',
            message=f'''Dear {full_name},
                        Your product "{instance.name}" has been denied by the admin.
                        Reason: {instance.reason or "No reason provided."}
                        Regards,
                        BestGlobeShop Team''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[seller.email],
            fail_silently=False
        )
        Notification.objects.create(
            user=seller,
            message=f'Your product "{instance.name}" has been denied.',
            reason=instance.reason  # Save reason in the notification
        )

# --------------------- Generic Signal Logic ---------------------#
# --------------------- OldProduct Signal ---------------------
@receiver(pre_save, sender=OldProduct)
def old_product_status_change(sender, instance, **kwargs):
    handle_product_status_change(sender, instance, model_name="Old")

# --------------------- Product Signal ---------------------
@receiver(pre_save, sender=Product)
def new_product_status_change(sender, instance, **kwargs):
    handle_product_status_change(sender, instance, model_name="New")

# --------------------- GroceryProduct Signal ---------------------
@receiver(pre_save, sender=GroceryProduct)
def grocery_product_status_change(sender, instance, **kwargs):
    handle_product_status_change(sender, instance, model_name="Grocery")

# --------------------- MedicineProduct Signal ---------------------
@receiver(pre_save, sender=MedicineProduct)
def medicine_product_status_change(sender, instance, **kwargs):
    handle_product_status_change(sender, instance, model_name="Medicine")




#### SELLER AACOUNT DELETE BY ADMIN AND SEND EMAIL TO SELLER ####
@receiver(post_delete, sender=VendorProfile)
def notify_seller_on_account_deletion(sender, instance, **kwargs):
    try:
        user = instance.user
        full_name = f"{user.first_name} {user.last_name}".strip()
        send_mail(
            subject='Your Seller Account Has Been Deleted',
            message=f'''Dear {full_name},
                    Your seller account on BestGlobeShop has been permanently deleted after admin approval of your deletion request.
                    If this was not intentional, please contact our support team.
                    Regards,  
                    BestGlobeShop Team
                    ''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
    except Exception as e:
        print("Error sending deletion email to seller:", e)




#### SELLER REGISTRATION APPROVAL BY ADMIN ####

@receiver(post_save, sender=VendorProfile)
def notify_seller_on_approval(sender, instance, created, **kwargs):
    # Only trigger on update, not creation
    if not created:
        try:
            old_instance = sender.objects.get(pk=instance.pk)
        except sender.DoesNotExist:
            return
        # Check if is_approved changed from False to True
        if not old_instance.is_approved and instance.is_approved:
            send_mail(
                subject='[Approved] Your Seller Account is Now Active',
                message=f'''Dear {instance.business_name},
                        Your seller account has been approved by the admin. You can now start listing your products on BestGlobeShop.
                        Thank you for joining us!
                        Regards,
                        BestGlobeShop Team
                        ''',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[instance.email],
                fail_silently=False
            )











###---------- DELETE GROCERY, MEDICINE, NEW, OLD PRODUCTS  AND THIER INSTANCE'S -------------####

def delete_product_on_approval(instance, model_name):
    seller = instance.vendor.user
    full_name = f"{seller.first_name} {seller.last_name}".strip()
    # Email seller
    send_mail(
        subject=f'[Deleted] Your {model_name} Product Was Deleted',
        message=f'''Dear {full_name},
                Your {model_name.lower()} product "{instance.name}" has been removed from BestGlobeShop after admin approval.
                Reason: {instance.reason or "No reason provided."}
                Regards,
                BestGlobeShop Team
                ''',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[seller.email],
        fail_silently=False,
    )
    # Create notification
    Notification.objects.create(
        user=seller,
        message=f'Your {model_name} product "{instance.name}" was deleted by admin.',
        reason=instance.reason
    )
    # Delete associated images
    image_filter = {
        "Old": {"old_product": instance},
        "New": {"product": instance},
        "Grocery": {"grocery_product": instance},
        "Medicine": {"medicine_product": instance},
        # "Auction": {"auction_product": instance},
    }
    images = ProductImage.objects.filter(**image_filter[model_name])
    for img in images:
        if img.image and img.image.storage.exists(img.image.name):
            img.image.delete(save=False)
        img.delete()
    instance.delete()


# --------------------- Generic Signal Logic For Delete ---------------------
# signals for the grocery, medicine, new and old_products
@receiver(pre_save, sender=OldProduct)
def delete_old_product(sender, instance, **kwargs):
    if instance.pk:
        old = OldProduct.objects.get(pk=instance.pk)
        if not old.delete_approved and instance.delete_approved:
            delete_product_on_approval(instance, "Old")

@receiver(pre_save, sender=Product)
def delete_new_product(sender, instance, **kwargs):
    if instance.pk:
        old = Product.objects.get(pk=instance.pk)
        if not old.delete_approved and instance.delete_approved:
            delete_product_on_approval(instance, "New")

@receiver(pre_save, sender=GroceryProduct)
def delete_grocery_product(sender, instance, **kwargs):
    if instance.pk:
        old = GroceryProduct.objects.get(pk=instance.pk)
        if not old.delete_approved and instance.delete_approved:
            delete_product_on_approval(instance, "Grocery")

@receiver(pre_save, sender=MedicineProduct)
def delete_medicine_product(sender, instance, **kwargs):
    if instance.pk:
        old = MedicineProduct.objects.get(pk=instance.pk)
        if not old.delete_approved and instance.delete_approved:
            delete_product_on_approval(instance, "Medicine")




@receiver(pre_save, sender=AuctionProduct)
def delete_auction_product(sender, instance, **kwargs):
    if instance.pk:
        old = AuctionProduct.objects.get(pk=instance.pk)
        if not old.delete_approved and instance.delete_approved:
            delete_product_on_approval(instance, "Auction")
