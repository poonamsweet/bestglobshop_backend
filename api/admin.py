from django.contrib import admin
from .models import *

admin.site.register(UserProfile)
admin.site.register(VendorProfile)
admin.site.register(Address)
admin.site.register(Category)
admin.site.register(SubCategory)
admin.site.register(Brand)
admin.site.register(Size)
admin.site.register(Color)
admin.site.register(Dimension)
# admin.site.register(ProductImage)
@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'product', 'image', 'delete_requested']
    # list_editable = ['is_approved','delete_approved']
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Policie)
admin.site.register(Blog)
admin.site.register(HeroSlide)
admin.site.register(ReelsVideo)

## new added
admin.site.register(EmailOTP)
admin.site.register(ReturnOrder)
admin.site.register(CourierPartner)
admin.site.register(ReturnTrackingEvent)
admin.site.register(ProductReview)
admin.site.register(Claim)
admin.site.register(CatalogUpload)
admin.site.register(WarehouseJoin)
admin.site.register(WarehouseCallbackRequest)
admin.site.register(PromotionEvent)
admin.site.register(Participation)
admin.site.register(FlexiGrowthOffer)
admin.site.register(DailyDeal)
admin.site.register(FlashEvent)
admin.site.register(CustomersOrderTrackingEvent)
admin.site.register(InstantCashRequest)
admin.site.register(ProductAnswer)
admin.site.register(ProductQuestion)
admin.site.register(BulkImageUpload)
admin.site.register(BulkImageUploadItem)





# admin.site.register(Product)
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'id', 'is_approved', 'delete_requested']
    # list_editable = ['is_approved','delete_approved']
# admin.site.register(OldProduct)
@admin.register(OldProduct)
class OldProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'id', 'is_approved', 'delete_requested']
    # list_editable = ['is_approved','delete_approved']
# admin.site.register(MedicineProduct)
@admin.register(MedicineProduct)
class MedicineProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'id', 'is_approved', 'delete_requested']
    # list_editable = ['is_approved','delete_approved',]
# admin.site.register(GroceryProduct)
@admin.register(GroceryProduct)
class GroceryProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'id', 'is_approved', 'delete_requested']
    # list_editable = ['is_approved','delete_approved']

@admin.register(AuctionProduct)
class AuctionProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'id', 'is_approved', 'delete_requested',]
    # list_editable = ['is_approved','delete_approved']
admin.site.register(AuctionBid)
admin.site.register(FavouriteProduct)
admin.site.register(VendorBankDetail)
# admin.site.register(PendingProduct)
# admin.site.register(Notification)
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['id','user', 'message','is_read']
    # list_editable = ['is_read']






# def save_model(self, request, obj, form, change):
#     super().save_model(request, obj, form, change)
#     form.save_m2m()
#     # Now it's safe to access M2M fields if needed
