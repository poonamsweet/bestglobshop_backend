from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils.text import slugify  
from django.core.files.storage import default_storage

from django.utils import timezone  # ✅ Add this
from datetime import timedelta
import json
from django.db import models
from django.conf import settings
import uuid
from django.utils import timezone

class UserProfile(models.Model):  # Customer
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    same= models.CharField(unique=True,null=True, blank=True) 
    bio = models.TextField(blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    google_id = models.CharField(max_length=255, null=True, blank=True)
    # facebook_id = models.CharField(max_length=255, blank=True, null=True)  # Facebook ID
    # apple_id = models.CharField(max_length=255, blank=True, null=True)  # Apple ID
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # purchased_products = models.ManyToManyField('Product', blank=True, related_name='purchased_by')
    def __str__(self):
        return f"{self.user.username} (ID: {self.user.id})"
    
class VendorProfile(models.Model): #seller
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='vendor_profile')
    business_name = models.CharField(max_length=255, blank=True, null=True)
    business_description = models.TextField(blank=True, null=True)
    business_logo = models.ImageField(upload_to='vendor_logos/', blank=True, null=True)
    business_address = models.TextField(blank=True, null=True)
    business_phone = models.CharField(max_length=15, blank=True, null=True)
    email = models.EmailField(unique=True, blank=True, null=True)  # Add email field
    is_approved = models.BooleanField(default=False)  # Admin approval for vendors
    GST_No = models.CharField(max_length=15, blank=True, null=True)  # Optional GST Number
    created_at = models.DateTimeField(auto_now_add=True)
    pending_deletion = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} (ID: {self.user.id})"

    
class Address(models.Model): # both user and vendor need to have address
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    address_line1 = models.CharField(max_length=255, blank=True, null=True)
    address_line2 = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.address_line1}, {self.city}, {self.country}"
    

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True, default="")
    image = models.ImageField(upload_to="category/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class SubCategory(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subcategories', blank=True, null=True)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True, default="")
    image = models.ImageField(upload_to="subcategory/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name

class CatalogUpload(models.Model):
    QC_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("in_progress", "In Progress"),
        ("pass", "QC Passed"),
        ("error", "QC Error"),
    ]

    UPLOAD_TYPE_CHOICES = [
        ("single", "Single"),
        ("bulk", "Bulk"),
    ]

    user = models.ForeignKey(VendorProfile, on_delete=models.CASCADE, related_name="catalog_uploads")
    upload_type = models.CharField(max_length=20, choices=UPLOAD_TYPE_CHOICES)
    file = models.FileField(upload_to="catalog_uploads/", null=True, blank=True)  # only for bulk
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="catalog_uploads")
    subcategory = models.ForeignKey(SubCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="catalog_uploads")
    file_id = models.CharField(max_length=100, unique=True)
    rows = models.PositiveIntegerField(default=0)
    qc_status = models.CharField(max_length=20, choices=QC_STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.upload_type} upload by {self.user.user.username} ({self.qc_status})"


class Brand(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True, null=True, default="")
    logo = models.ImageField(upload_to="brand_logos/", storage=default_storage, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Size(models.Model):
    name = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Color(models.Model):
    name = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    

class Dimension(models.Model):
    length = models.DecimalField(max_digits=10, decimal_places=2)
    width = models.DecimalField(max_digits=10, decimal_places=2)
    height = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.length} x {self.width} x {self.height}"  

class Product(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
    ]
    vendor = models.ForeignKey(VendorProfile, on_delete=models.CASCADE, related_name='products', blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', blank=True, null=True)
    subcategory = models.ForeignKey(SubCategory, on_delete=models.CASCADE, related_name='products', blank=True, null=True)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='products', blank=True, null=True)
    dimension = models.ForeignKey(Dimension, on_delete=models.CASCADE, related_name='products', blank=True, null=True)
    size = models.ManyToManyField(Size, blank=True)
    color = models.ManyToManyField(Color, blank=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(max_length=1000, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    stock_quantity = models.IntegerField(default=0, null=False, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Admin approval for vendors
    is_approved = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True) # Indicates if the product is active and available
    deny = models.BooleanField(default=False)
    delete_requested = models.BooleanField(default=False)
    product_type = models.CharField(max_length=100, blank=True, null=True, default="product")
    reason = models.TextField(null=True, blank=True)
    delete_approved = models.BooleanField(default=False)  # 👈 NEW FIELD
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")


    def __str__(self):
        return f"{self.id} - {self.name}"

class OldProduct(Product):
    condition = models.CharField(max_length=100, blank=True, null=True)
    usage_duration = models.CharField(max_length=50, blank=False, null=False)
    purchase_date = models.DateField(blank=True, null=True)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    reason_for_selling = models.TextField(blank=False, null=False)
    warranty_remaining = models.CharField(max_length=50, blank=True, null=True)
    defects_or_issues = models.TextField(blank=False, null=False)
    is_refurbished = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.id} - {self.name}"

class MedicineProduct(Product):
    drug_name = models.CharField(max_length=255)
    brand_name = models.CharField(max_length=255, blank=True, null=True)
    composition = models.TextField()
    manufacturer = models.CharField(max_length=255)
    batch_number = models.CharField(max_length=100)
    expiry_date = models.DateField()
    manufacture_date = models.DateField(blank=True, null=True)
    prescription_required = models.BooleanField(default=True)
    schedule = models.CharField(max_length=50, blank=True, null=True)
    mrp = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    uses = models.TextField(blank=True, null=True)
    side_effects = models.TextField(blank=True, null=True)
    precautions = models.TextField(blank=True, null=True)
    dosage_form = models.CharField(max_length=100, blank=True, null=True)
    pack_size = models.CharField(max_length=100, blank=True, null=True)
    license_number = models.CharField(max_length=100, blank=True, null=True)
    fssai_license_number = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.id} - {self.drug_name}"

class GroceryProduct(Product):
    expiry_date = models.DateField(blank=True, null=True)
    manufacture_date = models.DateField(blank=True, null=True)
    weight = models.DecimalField(max_digits=10, decimal_places=2)
    weight_unit = models.CharField(max_length=10)
    ingredients = models.TextField(blank=True, null=True)
    is_organic = models.BooleanField(default=False)
    nutritional_info = models.TextField(blank=True, null=True)
    storage_instructions = models.TextField(blank=True, null=True)
    is_veg = models.BooleanField(default=True)
    fssai_license_number = models.CharField(max_length=20, blank=True, null=True)


class AuctionProduct(Product):
    # vendor = models.ForeignKey(VendorProfile, on_delete=models.CASCADE, related_name='auction_products')
    # name = models.CharField(max_length=255)
    # description = models.TextField(blank=True, null=True)
    starting_bid = models.DecimalField(max_digits=10, decimal_places=2)
    current_bid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    current_winner = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='winning_auctions')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    # created_at = models.DateTimeField(auto_now_add=True)
    # updated_at = models.DateTimeField(auto_now=True)
    # is_approved = models.BooleanField(default=False)  # Admin approval for vendors
    # is_active = models.BooleanField(default=True)
    # deny = models.BooleanField(default=False)
    # delete_requested = models.BooleanField(default=False)
    # delete_approved = models.BooleanField(default=False)  # 👈 NEW FIELD
    # pending_data = models.JSONField(null=True, blank=True)  # Store pending data as JSON for update the product details


    def __str__(self):
        return self.name

class AuctionBid(models.Model):
    auction_product = models.ForeignKey(AuctionProduct, on_delete=models.CASCADE, related_name='bids')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    bid_amount = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.bid_amount}"

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', null=True, blank=True)
    old_product = models.ForeignKey(OldProduct, on_delete=models.CASCADE, related_name='old_product_images', null=True, blank=True)
    grocery_product = models.ForeignKey(GroceryProduct, on_delete=models.CASCADE, related_name='grocery_product_images', null=True, blank=True)
    medicine_product = models.ForeignKey(MedicineProduct, on_delete=models.CASCADE, related_name='medicine_product_images', null=True, blank=True)
    auction_product = models.ForeignKey(AuctionProduct, on_delete=models.CASCADE, related_name='auction_product_images', null=True, blank=True)
    image = models.ImageField(upload_to="product_images/", null=True, blank=True)
    video = models.FileField(upload_to="product_videos/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    delete_requested = models.BooleanField(default=False)
        # Add __str__ for better admin/debug visibility
    def __str__(self):
        return f"Image {self.id}"

    def clean(self):
        # If neither image nor video is provided
        if not self.image and not self.video:
            raise ValidationError("At least an image is required.")

        # If only video is provided (image is missing)
        if not self.image and self.video:
            raise ValidationError("Video alone is not allowed. At least one image must be included.")

    def __str__(self):
        return f"Image for {self.product or self.old_product or self.grocery_product or self.medicine_product or self.auction_product}"
        
class Cart(models.Model):                                        
    user = models.OneToOneField(UserProfile, on_delete=models.CASCADE, related_name='cart', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart for {self.user.user.username}" if self.user else "Cart without user"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, blank=True, null=True)
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"in cart for {self.cart.user.user.username}" if self.cart and self.cart.user else "CartItem ---without user"
    

class Order(models.Model):
    class OrderStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        PROCESSING = 'PROCESSING', _('Processing')
        SHIPPED = 'SHIPPED', _('Shipped')
        DELIVERED = 'DELIVERED', _('Delivered')
        CANCELED = 'CANCELED', _('Canceled')

    class PaymentMethod(models.TextChoices):
        COD = 'COD', _('Cash on Delivery')
        RAZORPAY = 'RAZORPAY', _('Razorpay')

    class PaymentStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        SUCCESS = 'SUCCESS', _('Success')
        FAILED = 'FAILED', _('Failed')
        REFUNDED = 'REFUNDED', _('Refunded')

    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='orders', blank=True, null=True)
    address = models.ForeignKey(Address, on_delete=models.SET_NULL, null=True, blank=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], default=0)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], default=0)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], default=0)

    order_status = models.CharField(max_length=20, choices=OrderStatus.choices, default=OrderStatus.PENDING)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.COD)
    payment_status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    transaction_id = models.CharField(max_length=255, null=True, blank=True)
    notes = models.TextField(blank=True)   
    tracking_number = models.CharField(max_length=50, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.id} by {self.user.user.username}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, blank=True, null=True)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)], blank=True, null=True)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.order.user.user.username} ordered {self.product.name}"
    

class Policie(models.Model):
    class PolicyType(models.TextChoices):
        TERMS_AND_CONDITIONS = 'TERMS_AND_CONDITIONS', _('Terms and Conditions')
        CANCELLATION_AND_REFUND = 'CANCELLATION_AND_REFUND', _('Cancellation and Refund')
        SHIPPING_AND_DELIVERY = 'SHIPPING_AND_DELIVERY', _('Shipping and Delivery')

    type = models.CharField(max_length=200, choices=PolicyType.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.type

class Blog(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to="blog/", null=True, blank=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class HeroSlide(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to="hero_slides/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title




class ReelsVideo(models.Model):
    title = models.CharField(max_length=255, blank=True, null=True) 
    description = models.TextField(blank=True, null=True)
    video = models.FileField(upload_to='reels_videos/', blank=False, null=False)
    thumbnail = models.ImageField(upload_to='reels_thumbnails/', blank=True, null=True)  # Optional thumbnail image
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)  # Reference to user who uploaded the video
    status = models.CharField(max_length=50, choices=[('pending', 'Pending'), ('approved', 'Approved')], default='pending')
    video_type = models.CharField(max_length=10, blank=True, null=True)   # No predefined choices, can be set dynamically from frontend

    # def __str__(self):
    #     return self.title


## Email OTP model
class EmailOTP(models.Model):  # Temporary OTP table
    email = models.EmailField(unique=True)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    registration_data = models.TextField(blank=True, null=True)
    verified = models.BooleanField(default=False) 
    def is_valid(self):
        return timezone.now() < self.created_at + timedelta(minutes=35)


#### favourite product
class FavouriteProduct(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='favourite_products')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favourited_by', null=True, blank=True)
    auction_product = models.ForeignKey(AuctionProduct, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ('user', 'product', 'auction_product')

    def __str__(self):
        return f"{self.user.user.username} - {self.product.name}"


# vendor bank detail
class VendorBankDetail(models.Model):
    vendor = models.OneToOneField(VendorProfile, on_delete=models.CASCADE, related_name='bank_detail')
    account_holder_name = models.CharField(max_length=255)
    account_number = models.CharField(max_length=50)
    ifsc_code = models.CharField(max_length=20)
    bank_name = models.CharField(max_length=100)

# class PendingProduct(models.Model):
#     vendor = models.ForeignKey(VendorProfile, on_delete=models.CASCADE)
#     product_type = models.CharField(max_length=50, choices=[("old", "Old"), ("medicine", "Medicine"), ("grocery", "Grocery")])
#     pending_data = models.JSONField()
#     is_approved = models.BooleanField(default=False)
#     created_at = models.DateTimeField(auto_now_add=True)

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    reason = models.TextField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class CourierPartner(models.Model):
    name = models.CharField(max_length=100, unique=True)
    contact_number = models.CharField(max_length=20, blank=True, null=True)
    support_email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return self.name


class ReturnOrder(models.Model):
    RETURN_TYPE_CHOICES = [
        ("customer_return", "Customer Return"),  # customer initiated
        ("courier_return", "Courier Return (RTO)"),  # failed delivery, courier initiated
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("pickup_scheduled", "Pickup Scheduled"),
        ("in_transit", "In Transit"),
        ("completed", "Completed"),
    ]

    order = models.ForeignKey("Order", on_delete=models.CASCADE, related_name="returns")
    product = models.ForeignKey("Product", on_delete=models.SET_NULL, null=True, blank=True)
    return_type = models.CharField(max_length=20, choices=RETURN_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    reason = models.TextField(null=True, blank=True)

    courier_partner = models.ForeignKey(CourierPartner, null=True, blank=True, on_delete=models.SET_NULL)
    tracking_id = models.CharField(max_length=100, null=True, blank=True)

    initiated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="initiated_returns")

    initiated_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Return {self.id} for Order {self.order.id}"


class ReturnTrackingEvent(models.Model):
    return_order = models.ForeignKey(ReturnOrder, on_delete=models.CASCADE, related_name="tracking_events")
    status = models.CharField(max_length=50)  # e.g. "Pickup scheduled", "In Transit", "Delivered"
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.return_order.id} - {self.status}"


class CustomersOrderTrackingEvent(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='tracking_events')
    status = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']


class Claim(models.Model):
    CLAIM_TYPE_CHOICES = [
        ("refund", "Refund"),
        ("replacement", "Replacement"),
        ("damage", "Damage"),
        ("missing_item", "Missing Item"),
    ]

    CLAIM_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("in_review", "In Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("resolved", "Resolved"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="claims")
    order = models.ForeignKey("Order", on_delete=models.CASCADE, related_name="claims")
    product = models.ForeignKey("Product", on_delete=models.CASCADE, related_name="claims", null=True, blank=True)
    
    claim_type = models.CharField(max_length=50, choices=CLAIM_TYPE_CHOICES)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=50, choices=CLAIM_STATUS_CHOICES, default="pending")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Claim {self.id} - {self.claim_type} ({self.status})"


class BarcodedPackaging(models.Model):
    vendor = models.ForeignKey(VendorProfile, on_delete=models.CASCADE, related_name="barcoded_packaging")
    package_type = models.CharField(max_length=100)  # e.g. "small", "medium", "large"
    barcode = models.CharField(max_length=100, unique=True)  # QR/Barcode number
    quantity = models.PositiveIntegerField(default=1)
    purchased_at = models.DateTimeField(auto_now_add=True)
    scanned = models.BooleanField(default=False)
    scanned_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.barcode} - {self.package_type}"



class BulkImageUpload(models.Model):
    STATUS_CHOICES = [
        ("IN_PROGRESS", "In Progress"),
        ("COMPLETED", "Completed"),
        ("FAILED", "Failed"),
    ]

    upload_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="IN_PROGRESS")
    total_files = models.IntegerField(default=0)
    processed_files = models.IntegerField(default=0)
    result = models.JSONField(null=True, blank=True)  # summary / metadata
    error_message = models.TextField(null=True, blank=True)

    def __str__(self):
        return str(self.upload_id)


class BulkImageUploadItem(models.Model):
    """
    Track per-file status
    """
    upload = models.ForeignKey(BulkImageUpload, on_delete=models.CASCADE, related_name="items")
    original_file_name = models.CharField(max_length=512)
    stored_file = models.ImageField(upload_to="bulk_image/", null=True, blank=True)
    status = models.CharField(max_length=20, default="PENDING")  # PENDING, VALID, INVALID, SKIPPED
    reason = models.TextField(null=True, blank=True)
    product_image = models.ForeignKey('ProductImage', null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class ProductReview(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="reviews")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    order_item = models.ForeignKey(OrderItem, on_delete=models.CASCADE, related_name="reviews", null=True, blank=True)
    
    rating = models.PositiveIntegerField(default=5)  # 1 to 5 stars
    comment = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "product", "order_item")  # prevent duplicate reviews
    
    def __str__(self):
        return f"{self.product.name} - {self.rating}⭐"


class WarehouseJoin(models.Model):
    REGISTRATION_CHOICES = [
        ("pending", "Pending"),
        ("in_review", "In Review"),
        ("completed", "Completed"),
    ]

    DISPATCH_CHOICES = [
        ("inactive", "Inactive"),
        ("pending", "Pending"),
        ("active", "Active"),
    ]
    LOCATIONS = [
        ("Bangalore", "Bangalore"),
        ("Gurgaon", "Gurgaon"),
        ("Kolkata", "Kolkata"),
    ]

    STATES = [
        ("Karnataka", "Karnataka"),
        ("Haryana", "Haryana"),
        ("West Bengal", "West Bengal"),
        ("None", "None"),
    ]

    email = models.EmailField()
    registration_status = models.CharField(max_length=20, choices=REGISTRATION_CHOICES, default="pending")
    dispatch_status = models.CharField(max_length=20, choices=DISPATCH_CHOICES, default="inactive")

    supplier = models.ForeignKey(
        VendorProfile,
        on_delete=models.CASCADE,
        related_name="warehouse_joins"
    )
    phone_number = models.CharField(max_length=15)
    communication_email = models.EmailField()
    gst_number = models.CharField(max_length=50)

    preferred_location = models.CharField(max_length=20, choices=LOCATIONS)
    gst_registration_states = models.CharField(max_length=20, choices=STATES)

    gst_pitched_confirm = models.BooleanField(default=False)
    dsc_confirm = models.BooleanField(default=False)

    gst_portal_login_id = models.CharField(max_length=100, blank=True, null=True)
    gst_portal_password = models.CharField(max_length=100, blank=True, null=True)

    karnataka_username = models.CharField(max_length=100, blank=True, null=True)
    karnataka_password = models.CharField(max_length=100, blank=True, null=True)

    haryana_username = models.CharField(max_length=100, blank=True, null=True)
    haryana_password = models.CharField(max_length=100, blank=True, null=True)

    kolkata_username = models.CharField(max_length=100, blank=True, null=True)
    kolkata_password = models.CharField(max_length=100, blank=True, null=True)

    regional_gst_docs = models.FileField(upload_to="gst_docs/", blank=True, null=True)
    merged_gst_docs = models.FileField(upload_to="gst_docs/merged/", blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"WarehouseJoin - {self.supplier_id}"
    

class WarehouseCallbackRequest(models.Model):
    email = models.EmailField()
    account_name = models.CharField(max_length=150)
    mobile_number = models.CharField(max_length=15)
    panel_url = models.URLField()
    captcha = models.CharField(max_length=100) 

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"CallbackRequest - {self.account_name} ({self.email})"


class InfluencerProfile(models.Model):
    PLATFORM_CHOICES = [
        ("instagram", "Instagram"),
        ("youtube", "YouTube"),
        ("meesho", "Meesho App"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='influencer_profile')
    # store active platforms for this influencer
    platforms = models.JSONField(default=list, blank=True)  # e.g. ["instagram", "meesho"]
    is_opted_in = models.BooleanField(default=False)
    followers_count = models.PositiveIntegerField(default=0)
    reach_score = models.FloatField(default=0.0)
    engagement_rate = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # optional meta/info for analytics
    last_synced = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - Influencer"



class Campaign(models.Model):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("paused", "Paused"),
        ("completed", "Completed"),
    ]

    BID_TYPE_CHOICES = [
        ("CPC", "Cost Per Click"),
        ("CPM", "Cost Per Mille"),
    ]

    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    objective = models.CharField(max_length=100)
    daily_budget = models.DecimalField(max_digits=10, decimal_places=2)
    total_budget = models.DecimalField(max_digits=12, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    bid_type = models.CharField(max_length=10, choices=BID_TYPE_CHOICES, default="CPC")
    bid_amount = models.DecimalField(max_digits=6, decimal_places=2)
    products = models.JSONField(default=list, blank=True)  # store product IDs
    targeting = models.JSONField(default=dict, blank=True) # {age, gender, location, interest}
    impressions = models.IntegerField(default=0)
    clicks = models.IntegerField(default=0)
    orders = models.IntegerField(default=0)
    revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)
    total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=0.0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name



class PromotionEvent(models.Model):
    STATUS_CHOICES = [
        ("upcoming", "Upcoming"),
        ("live", "Live"),
        ("expired", "Expired"),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="upcoming")

    def save(self, *args, **kwargs):
        now = timezone.now()
        if self.start_date <= now <= self.end_date:
            self.status = "live"
        elif now > self.end_date:
            self.status = "expired"
        else:
            self.status = "upcoming"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Participation(models.Model):
    user_id = models.IntegerField()  # Can be ForeignKey(User) if using auth
    event = models.ForeignKey(PromotionEvent, on_delete=models.CASCADE, related_name="participants")
    joined_at = models.DateTimeField(auto_now_add=True)


class FlexiGrowthOffer(models.Model):
    title = models.CharField(max_length=255)
    details = models.TextField()
    discount_percentage = models.FloatField()
    valid_till = models.DateTimeField()


class DailyDeal(models.Model):
    product_name = models.CharField(max_length=255)
    discount_price = models.FloatField()
    original_price = models.FloatField()
    valid_date = models.DateField()


class FlashEvent(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    discount_percentage = models.FloatField()
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()


class InstantCashRequest(models.Model):
    STATUS_PENDING = "PENDING"
    STATUS_APPROVED = "APPROVED"
    STATUS_REJECTED = "REJECTED"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_REJECTED, "Rejected"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="instant_cash_requests")
    amount_requested = models.DecimalField(max_digits=10, decimal_places=2)
    purpose = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)

    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="instant_cash_decisions"
    )
    decided_at = models.DateTimeField(null=True, blank=True)
    admin_note = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.amount_requested} ({self.status})"



class ProductQuestion(models.Model):
    """
    Stores questions asked by users about a product.
    """
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="questions")
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="asked_questions")
    question = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    answered = models.BooleanField(default=False)

    def __str__(self):
        return f"Q by {self.user.user.username} on {self.product.name}"


class ProductAnswer(models.Model):
    """
    Stores answers by the vendor (seller) for a product question.
    """
    question = models.OneToOneField(ProductQuestion, on_delete=models.CASCADE, related_name="answer")
    vendor = models.ForeignKey(VendorProfile, on_delete=models.CASCADE, related_name="answers")
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"A by {self.vendor.user.username} for Q {self.question.id}"



