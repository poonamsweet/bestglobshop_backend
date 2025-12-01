from rest_framework import serializers
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import *
from decimal import Decimal
import uuid


# User Profile Register and Detail Serializer
# class UserProfileSerializer(serializers.ModelSerializer):
#     username = serializers.CharField(write_only=True)
#     password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    
#     class Meta:
#         model = UserProfile
#         fields = ('id', 'user', 'bio', 'phone_number', 'date_of_birth', 
#                  'profile_picture', 'created_at', 'updated_at',
#                  'username', 'password')
#         read_only_fields = ('id', 'created_at', 'updated_at', 'user')
#         depth = 1

#     def create(self, validated_data):
#         username = validated_data.pop('username')
#         password = validated_data.pop('password')
        
#         user = User.objects.create_user(
#             username=username,
#             password=password
#         )
#         profile = UserProfile.objects.create(
#             user=user,
#             **validated_data
#         )
#         return profile
    
class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    email = serializers.EmailField(write_only=True, required=False)   # Email from frontend

    class Meta:
        model = UserProfile
        fields = ('id', 'user', 'bio', 'phone_number', 'same', 'date_of_birth', 
                 'profile_picture', 'created_at', 'updated_at',
                 'username', 'password', 'email','google_id')  # Include email
        read_only_fields = ('id', 'created_at', 'updated_at', 'user')
        depth = 1

    def create(self, validated_data):
        username = validated_data.pop('username')
        password = validated_data.pop('password')
        email = validated_data.pop('email', None)  # Extract email

        # Check if email exists in UserProfile model
        if email and UserProfile.objects.filter(same=email).exists():
            raise serializers.ValidationError({"email": "This email already exists in UserProfile."})

        # Create user with email
        user = User.objects.create_user(
            username=username,
            password=password,
            email=email  
        )

        # Add the email to sameemail field in UserProfile
        profile = UserProfile.objects.create(
            user=user,
            same=email,  # Store email in sameemail field
            **validated_data
        )

        return profile

class VendorProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    email = serializers.EmailField(write_only=True)
    class Meta:
        model = VendorProfile
        exclude = ['user', 'is_approved', 'created_at']
    def create(self, validated_data):
        username = validated_data.pop('username')
        password = validated_data.pop('password')
        email = validated_data.pop('email')
        user = User.objects.create_user(username=username, password=password, email=email)
        vendor_profile = VendorProfile.objects.create(
            user=user,
            email=email,
            **validated_data
        )
        return vendor_profile


# Shipping Address Serializer
class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = '__all__'
        depth = 2

# Category Serializer
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'
        depth = 1


class SubCategorySerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    class Meta:
        model = SubCategory
        fields = '__all__'
        depth = 1

class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = '__all__'
        depth = 1

class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = '__all__'
        depth = 1

class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = '__all__'
        depth = 1

class DimensionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dimension
        fields = '__all__'
        depth = 1

class ProductImageSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), required=True)
    image = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductImage
        # fields = '__all__'
        fields = ['id', 'image', 'product','video','auction_product'] 
        read_only_fields = ['auction_product']
        depth = 1
    
    def get_image(self, obj):
        if obj.image:
            return obj.image.url
        return None
# class ProductImageURLField(serializers.RelatedField):
#     def to_representation(self, value):
#         return value.image.url if value.image else None

class ProductQuestionSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = ProductQuestion
        fields = ['id', 'product', 'user', 'question', 'created_at', 'answered']
        read_only_fields = ['id', 'user', 'created_at', 'answered']


class ProductAnswerSerializer(serializers.ModelSerializer):
    vendor = serializers.StringRelatedField(read_only=True)
    question_detail = serializers.StringRelatedField(source='question', read_only=True)

    class Meta:
        model = ProductAnswer
        fields = ['id', 'question', 'question_detail', 'vendor', 'answer', 'created_at']
        read_only_fields = ['id', 'vendor', 'created_at']


class ProductAnswerNestedSerializer(serializers.ModelSerializer):
    vendor = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = ProductAnswer
        fields = ['id', 'answer', 'vendor', 'created_at']
class ProductQuestionWithAnswerSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    answer = ProductAnswerNestedSerializer(read_only=True)  # OneToOne relation

    class Meta:
        model = ProductQuestion
        fields = ['id', 'question', 'answered', 'user', 'answer', 'created_at']

class ProductSerializer(serializers.ModelSerializer):
    # Read-only nested serializers for GET requests
    vendor = VendorProfileSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    subcategory = SubCategorySerializer(read_only=True)
    brand = BrandSerializer(read_only=True)
    dimension = DimensionSerializer(read_only=True)
    size = SizeSerializer(many=True, read_only=True)
    color = ColorSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    questions = ProductQuestionWithAnswerSerializer(many=True, read_only=True)



    # Write-only fields for POST/PUT requests
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        write_only=True,
        source='category'
    )
    subcategory_id = serializers.PrimaryKeyRelatedField(
        queryset=SubCategory.objects.all(),
        write_only=True,
        source='subcategory'
    )
    brand_id = serializers.PrimaryKeyRelatedField(
        queryset=Brand.objects.all(),
        write_only=True,
        source='brand'
    )
    dimension_id = serializers.PrimaryKeyRelatedField(
        queryset=Dimension.objects.all(),
        write_only=True,
        source='dimension'
    )
    size_ids = serializers.PrimaryKeyRelatedField(
        queryset=Size.objects.all(),
        many=True,
        write_only=True,
        source='size'
    )
    color_ids = serializers.PrimaryKeyRelatedField(
        queryset=Color.objects.all(),
        many=True,
        write_only=True,
        source='color'
    )

    class Meta:
        model = Product
        fields = [
            'id', 'vendor', 'name', 'description', 'price', 'stock_quantity',
            'category', 'subcategory', 'brand', 'dimension', 'size', 'color',
            'category_id', 'subcategory_id', 'brand_id', 'dimension_id', 
            'size_ids', 'color_ids',
            'images', 'created_at', 'updated_at','questions',
            # 'is_old'  # <-- Add this line
        ]
        depth = 1

    def create(self, validated_data):
        # Extract many-to-many relationships
        size_data = validated_data.pop('size', [])
        color_data = validated_data.pop('color', [])

        # Create the product instance
        product = Product.objects.create(**validated_data)

        # Set many-to-many relationships
        if size_data:
            product.size.set(size_data)
        if color_data:
            product.color.set(color_data)

        return product

    def update(self, instance, validated_data):
        # Extract many-to-many relationships
        size_data = validated_data.pop('size', None)
        color_data = validated_data.pop('color', None)

        # Update the instance
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        # Update many-to-many relationships if provided
        if size_data is not None:
            instance.size.set(size_data)
        if color_data is not None:
            instance.color.set(color_data)

        instance.save()
        return instance

    def get_images(self, obj):
        return [img.image.url for img in obj.old_product_images.all() if img.image]

class ProductReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    answer = ProductAnswerNestedSerializer(read_only=True)  # OneToOne relation

    class Meta:
        model = ProductReview
        fields = '__all__'


class AllProductSerializer(serializers.ModelSerializer):
    images = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'price', 'images']

    def get_images(self, obj):
        # Return list of image URLs
        return [img.image.url for img in obj.old_product_images.all() if img.image]

class ProductSerializerSeller(serializers.ModelSerializer):
    # images = serializers.SerializerMethodField()
    images = ProductImageSerializer(many=True, read_only=True)
    questions = ProductQuestionWithAnswerSerializer(many=True, read_only=True)
    reviews = ProductReviewSerializer(many=True, read_only=True)
    vendor_info = serializers.SerializerMethodField()
    class Meta:
        model = Product
        fields = '__all__'
        read_only_fields = ['is_approved']

    def get_images(self, obj):
        return [img.image.url for img in obj.old_product_images.all() if img.image]
    
    def get_vendor_info(self, obj):
        vendor = obj.vendor  # assuming your Product model has `vendor` FK
        if vendor:
            return {
                "id": vendor.id,
                "name": vendor.user.username,  
                "email": vendor.user.email
            }
        return None

class OldProductSerializer(serializers.ModelSerializer):
    images = serializers.SerializerMethodField()
    questions = ProductQuestionWithAnswerSerializer(many=True, read_only=True)
    reviews = ProductReviewSerializer(many=True, read_only=True)

    class Meta:
        model = OldProduct
        fields = '__all__'
        read_only_fields = ['is_approved']

    def get_images(self, obj):
        return [img.image.url for img in obj.old_product_images.all() if img.image]
        # fields = [
        #     'id', 'name', 'description', 'price', 'stock_quantity',
        #     'created_at', 'updated_at', 'vendor', 'category', 'subcategory',
        #     'brand', 'dimension', 'size', 'color', 'images'
        # ]

class MedicineProductSerializer(serializers.ModelSerializer):
    images = serializers.SerializerMethodField()
    questions = ProductQuestionWithAnswerSerializer(many=True, read_only=True)
    reviews = ProductReviewSerializer(many=True, read_only=True)


    class Meta:
        model = MedicineProduct
        fields = '__all__'
        read_only_fields = ['is_approved']
    def get_images(self, obj):
        return [img.image.url for img in obj.medicine_product_images.all() if img.image]

class GroceryProductSerializer(serializers.ModelSerializer):
    images = serializers.SerializerMethodField()
    questions = ProductQuestionWithAnswerSerializer(many=True, read_only=True)
    reviews = ProductReviewSerializer(many=True, read_only=True)


    class Meta:
        model = GroceryProduct
        fields = '__all__'
        read_only_fields = ['is_approved']
    def get_images(self, obj):
        return [img.image.url for img in obj.grocery_product_images.all() if img.image]




class AuctionBidSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuctionBid
        fields = ['id', 'user', 'bid_amount', 'timestamp']
        # read_only_fields = ['id', 'timestamp']

class AuctionProductSerializer(serializers.ModelSerializer):
    images = serializers.SerializerMethodField()
    bids = AuctionBidSerializer(many=True, read_only=True)
    questions = ProductQuestionWithAnswerSerializer(many=True, read_only=True)

    # videos = serializers.SerializerMethodField()
    class Meta:
        model = AuctionProduct
        fields = '__all__'
        read_only_fields = ['is_approved']
        # fields = [
        #     'id', 'vendor', 'name', 'description', 'starting_bid', 'current_bid',
        #     'current_winner', 'start_time', 'end_time', 'is_active', 'created_at', 'updated_at', 'bids','auction_product_images'
        # ]
        depth = 1

    def get_images(self, obj):
        return [img.image.url for img in obj.auction_product_images.all() if img.image]

    # def get_videos(self, obj):
    #     return [
    #         {"id": vid.id, "url": vid.video.url}
    #         for vid in obj.auction_product_images.filter(video__isnull=False)
    #     ]
    # def validate_starting_bid(self, value):
    #     if value <= 0:
    #         raise serializers.ValidationError("Starting bid must be greater than zero.")
    #     return value

    # def validate_current_bid(self, value):
    #     if value <= 0:
    #         raise serializers.ValidationError("Current bid must be greater than zero.")
    #     return value

    # def validate_start_time(self, value):
    #     if value < timezone.now():
    #         raise serializers.ValidationError("Start time must be in the future.")
    #     return value

    # def validate_end_time(self, value):
    #     if value <= self.initial_data.get('start_time'):
    #         raise serializers.ValidationError("End time must be after start time.")
    #     return value

    # def validate(self, data):
    #     if 'current_bid' in data and 'current_winner' in data:
    #         if data['current_bid'] <= 0:
    #             raise serializers.ValidationError("Current bid must be greater than zero.")
    #         if data['current_winner'] is not None and not isinstance(data['current_winner'], UserProfile):
    #             raise serializers.ValidationError("Current winner must be a valid UserProfile instance.")
    #     return data

    # def create(self, validated_data):
    #     # Create the AuctionProduct instance
    #     auction_product = AuctionProduct.objects.create(**validated_data)

    #     # Set the current_bid and current_winner fields to the starting_bid and None
    #     auction_product.current_bid = auction_product.starting_bid
    #     auction_product.current_winner = None
    #     auction_product.save()

    #     return auction_product

    # def update(self, instance, validated_data):
    #     # Update the instance
    #     for attr, value in validated_data.items():
    #         setattr(instance, attr, value)

    #     instance.save()
    #     return instance
        

class AuctionProductCreatePendingSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, required=True)
    description = serializers.CharField(required=True)
    category = serializers.IntegerField(required=True) # Assuming you'll pass category ID
    starting_bid = serializers.DecimalField(max_digits=10, decimal_places=2, required=True)
    # Add other fields the seller needs to submit for the product
    # e.g., brand, condition, etc.

    def validate_category_id(self, value):
        if not Category.objects.filter(id=value).exists(): # Make sure Category is imported
            raise serializers.ValidationError("Invalid Category ID.")
        return value

    class Meta:
        # This serializer doesn't directly map to a model's fields for saving,
        # but it validates the input for pending_data.
        pass

class CartItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_name', 'quantity', 'created_at', 'updated_at']  # Removed the cart field
        read_only_fields = ['id', 'created_at', 'updated_at']
        depth = 1

# class CartItemSerializer(serializers.ModelSerializer):
#     product_name = serializers.CharField(source="product.name", read_only=True)

#     class Meta:
#         model = CartItem
#         fields = ['id', 'cart', 'product', 'product_name', 'quantity', 'created_at', 'updated_at']
#         read_only_fields = ['id', 'created_at', 'updated_at']
#         depth = 1

class CartSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=UserProfile.objects.all(), required=False)
    items = CartItemSerializer(many=True)

    class Meta:
        model = Cart
        fields = '__all__'

    def create(self, validated_data):
        """
        Ensure that a cart is created only if the user does not already have one.
        """
        user = self.context['request'].user

        if not hasattr(user, 'profile'):
            raise serializers.ValidationError({"detail": "User profile is required to create a cart."})

        # Ensure only one cart exists per user
        cart, created = Cart.objects.get_or_create(user=user.profile)

        return cart  # Return the existing cart instead of creating a new one 
    def update(self, instance, validated_data):
        """
        Allow updating cart items when updating the cart.
        """
        items_data = validated_data.pop('items', [])

        # ✅ update cart base fields (if any like is_active)
        instance = super().update(instance, validated_data)

        # ✅ update cart items
        for item_data in items_data:
            item_id = item_data.get('id', None)
            if item_id:
                # update existing item
                cart_item = instance.items.get(id=item_id)
                for attr, value in item_data.items():
                    setattr(cart_item, attr, value)
                cart_item.save()
            else:
                # create new item
                instance.items.create(**item_data)

        return instance



class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_size = serializers.CharField(source="product.size.name", read_only=True)
    product_color = serializers.CharField(source="product.color.name", read_only=True)


    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())

    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'product', 'product_name','product_size','product_color', 'quantity', 'final_price', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, data):
        request = self.context.get('request')
        if 'order' in data and not Order.objects.filter(
            id=data['order'].id, 
            user=request.user.profile
        ).exists():
            raise ValidationError("The specified order does not belong to the authenticated user.")
        return data

class SellerOrderSerializer(serializers.ModelSerializer):
    items = serializers.SerializerMethodField()
    vendor = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "id",
            "user",
            "vendor",
            "items",
            "total_price",
            "subtotal",
            "shipping_cost",
            "discount",
            "order_status",
            "payment_method",
            "payment_status",
            "transaction_id",
            "notes",
            "created_at",
            "updated_at",
            "address",
        ]

    def get_items(self, obj):
        """Return only items belonging to the logged-in vendor"""
        request = self.context.get("request")
        vendor_profile = getattr(request.user, "vendor_profile", None)
        if not vendor_profile:
            return []
        
        items = obj.items.filter(product__vendor=vendor_profile)
        return OrderItemSerializer(items, many=True, context=self.context).data

    def get_vendor(self, obj):
        """Return only the logged-in vendor"""
        request = self.context.get("request")
        vendor_profile = getattr(request.user, "vendor_profile", None)
        return [vendor_profile.email] if vendor_profile else []



class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    address_details = AddressSerializer(source='address', read_only=True)
    address = serializers.PrimaryKeyRelatedField(
        queryset=Address.objects.all(),
        required=True
    )

    class Meta:
        model = Order
        fields = '__all__'
        depth = 1

    def validate_address(self, value):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("Authentication required")
            
        # Verify the shipping address belongs to the user
        if value.user != request.user:
            raise serializers.ValidationError("Invalid shipping address")
        return value


## new serializer for seller order items
class SellerOrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name')
    product_id = serializers.IntegerField(source='product.id')
    category = serializers.CharField(source='product.category.name')
    subcategory = serializers.CharField(source='product.subcategory.name')
    size = serializers.CharField(source='product.size', default="N/A")
    color = serializers.CharField(source='product.color', default="N/A")
    order_id = serializers.IntegerField(source='order.id')
    status = serializers.CharField(source='order.order_status')
    total_price = serializers.DecimalField(source='order.total_price', max_digits=10, decimal_places=2)
    created_at = serializers.DateTimeField(source='order.created_at')
    # Accessing User model fields through UserProfile
    user_id = serializers.IntegerField(source='order.user.user.id')
    user_name = serializers.CharField(source='order.user.user.username')

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'order_id',
            'product_id',
            'user_id',
            'user_name',
            'status',
            'total_price',
            'created_at',
            'product_name',
            'category',
            'subcategory',
            'size',
            'color',
            'quantity',
            'final_price',
        ]
        # read_only_fields = ['id', 'product_name', 'category', 'subcategory', 'size', 'color']

class PolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = Policie
        fields = '__all__'
        depth = 1


class BlogSerializer(serializers.ModelSerializer):
    class Meta:
        model = Blog
        fields = '__all__'
        depth = 1

class HeroSlideSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeroSlide
        fields = '__all__'
        depth = 1



#==============================================================================

class OrderItemSerializerr(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'quantity', 'price']
        read_only_fields = ['price']  # Price will be set automatically from product

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError("Quantity must be at least 1")
        return value

    def validate(self, data):
        # Get product and validate stock
        product = data['product']
        quantity = data['quantity']
        
        if not product:
            raise serializers.ValidationError({"product": "Product is not available"})
        
        if product.stock < quantity:
            raise serializers.ValidationError(
                {"quantity": f"Only {product.stock} items available in stock"}
            )
        
        # Set price from product
        data['price'] = product.price
        
        return data


class OrderSerializerr(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)
    user_details = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'user', 'user_details', 'shipping_address', 'total_price', 'subtotal',
            'shipping_cost', 'discount', 'status', 'status_display',
            'payment_method', 'payment_status', 'payment_status_display',
            'items', 'created_at', 'updated_at', 'tracking_number', 'notes'
        ]
        read_only_fields = [
            'user', 'total_price', 'subtotal', 'payment_status', 
            'user_details', 'created_at', 'updated_at'
        ]

    def get_user_details(self, obj):
        return {
            'username': obj.user.user.username,
            'email': obj.user.user.email,
            'phone_number': obj.user.phone_number
        }

    def validate(self, data):
        # Validate shipping address belongs to user
        shipping_address = data.get('shipping_address')
        user = self.context['request'].user.profile
        
        if shipping_address and shipping_address.user != user:
            raise serializers.ValidationError(
                {"shipping_address": "This shipping address doesn't belong to you"}
            )

        return data

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("At least one item is required")
        return items

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        
        # Initialize order with zero values
        validated_data['total_price'] = Decimal('0')
        validated_data['subtotal'] = Decimal('0')
        
        # Create order
        order = Order.objects.create(**validated_data)
        
        # Create order items
        total = Decimal('0')
        for item_data in items_data:
            product = item_data['product']
            quantity = item_data['quantity']
            price = product.price
            
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=price
            )
            
            # Update product stock
            product.stock -= quantity
            product.save()
            
            total += price * quantity
        
        # Calculate final totals
        order.subtotal = total
        order.total_price = total + order.shipping_cost - order.discount
        order.save()
        
        return order

    def to_representation(self, instance):
        # Get the default representation
        ret = super().to_representation(instance)
        
        # Format decimal fields to string with 2 decimal places
        decimal_fields = ['total_price', 'subtotal', 'shipping_cost', 'discount']
        for field in decimal_fields:
            if field in ret:
                ret[field] = "{:.2f}".format(float(ret[field]))
        
        return ret
    


    # serializers.py



class ReelsVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReelsVideo
        fields = [
            'id', 'title', 'description', 'video', 'thumbnail', 
            'uploaded_at', 'uploaded_by', 'status', 'video_type'
        ]
        read_only_fields = ['uploaded_at', 'uploaded_by', 'status']





class ChangePasswordSerializer(serializers.Serializer):
    currentPassword = serializers.CharField(required=True)
    newPassword = serializers.CharField(required=True)
    confirmPassword = serializers.CharField(required=True)

    def validate(self, data):
        if data['newPassword'] != data['confirmPassword']:
            raise serializers.ValidationError("New password and confirmation do not match")
        return data
    

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['profile_picture']


# user pfrofile update serializers
class ProfileUpdateSerializer(serializers.ModelSerializer):
    username = serializers.CharField(write_only=True)
    first_name = serializers.CharField(source='user.first_name')
    last_name = serializers.CharField(source='user.last_name')
    email = serializers.EmailField(source='user.email')

    bio = serializers.CharField()
    phone_number = serializers.CharField(max_length=20, allow_blank=True)
    date_of_birth = serializers.DateField(allow_null=True, required=False)
    profile_picture = serializers.ImageField(allow_null=True, required=False)

    class Meta:
        model = UserProfile
        fields = (
            'user', 'bio', 'phone_number', 'date_of_birth', 'profile_picture', 
            'username', 'first_name', 'last_name', 'email'
        )
        depth = 0

    def create(self, validated_data):
        username = validated_data.pop('username')
        user_data = validated_data.pop('user', {})  # Safely extract user data
        user = User.objects.create_user(username=username, **user_data)

        profile = UserProfile.objects.create(user=user, **validated_data)
        return profile

    def update(self, instance, validated_data):
        username = validated_data.get('username', None)
        if username:
            instance.user.username = username
            instance.user.save()

        # Safely extract the user data for updating
        user_data = validated_data.pop('user', None)
        if user_data:
            # Update User fields
            instance.user.first_name = user_data.get('first_name', instance.user.first_name)
            instance.user.last_name = user_data.get('last_name', instance.user.last_name)
            instance.user.email = user_data.get('email', instance.user.email)
            instance.user.save()

        # Update UserProfile fields
        instance.bio = validated_data.get('bio', instance.bio)
        instance.phone_number = validated_data.get('phone_number', instance.phone_number)
        instance.date_of_birth = validated_data.get('date_of_birth', instance.date_of_birth)
        instance.profile_picture = validated_data.get('profile_picture', instance.profile_picture)

        instance.save()
        return instance

### favourite product serializers
class FavouriteProductSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    user = UserProfileSerializer(read_only=True)
    product_type = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField()
    
    class Meta:
        model = FavouriteProduct
        # fields = '__all__'
        fields = ['id', 'product_type', 'images', 'product', 'user', 'created_at',] 
        depth = 1

    def get_product_type(self, obj):
        if hasattr(obj, 'auction_product') and obj.auction_product:
            return 'auction'
        elif obj.product:
            if hasattr(obj.product, 'oldproduct'):
                return 'old'
            elif hasattr(obj.product, 'groceryproduct'):
                return 'grocery'
            elif hasattr(obj.product, 'medicineproduct'):
                return 'medicine'
            else:
                return 'new'
        return None


    def get_images(self, obj):
        request = self.context.get('request')
        product = obj.product
        image_qs = None
        # Check for related types in Product using reverse one-to-one relationships
        if hasattr(product, 'auctionproduct'):
            image_qs = ProductImage.objects.filter(auction_product=product.auctionproduct)
        elif hasattr(product, 'oldproduct'):
            image_qs = ProductImage.objects.filter(old_product=product.oldproduct)
        elif hasattr(product, 'groceryproduct'):
            image_qs = ProductImage.objects.filter(grocery_product=product.groceryproduct)
        elif hasattr(product, 'medicineproduct'):
            image_qs = ProductImage.objects.filter(medicine_product=product.medicineproduct)
        else:
            image_qs = ProductImage.objects.filter(product=product)
        return [
            {
                "id": img.id,
                "url": request.build_absolute_uri(img.image.url) if request and img.image else ""
            }
            for img in image_qs
        ]


class VendorBankDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = VendorBankDetail
        fields = '__all__'
        read_only_fields = ['vendor']
    
class SellerPayoutTransactionSerializer(serializers.Serializer):
    transactionId = serializers.CharField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    status = serializers.CharField()
    date = serializers.DateField()
    orderId = serializers.CharField()
    method = serializers.CharField()

class SellerNextPayoutSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    expectedDate = serializers.DateField()

class SellerPayoutSerializer(serializers.Serializer):
    availableBalance = serializers.DecimalField(max_digits=10, decimal_places=2)
    pendingAmount = serializers.DecimalField(max_digits=10, decimal_places=2)
    lifetimeEarnings = serializers.DecimalField(max_digits=10, decimal_places=2)
    nextPayout = SellerNextPayoutSerializer()
    transactionHistory = SellerPayoutTransactionSerializer(many=True)



class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'message', 'reason', 'is_read', 'created_at']



class ReturnCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReturnOrder
        fields = ["order", "product", "return_type", "reason"]

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            validated_data["initiated_by"] = request.user

        # ✅ auto-generate tracking_id
        validated_data["tracking_id"] = f"RET-{uuid.uuid4().hex[:10].upper()}"
        return super().create(validated_data)

class CourierPartnerSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourierPartner
        fields = ["id", "name", "contact_number", "support_email"]


class ReturnTrackingEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReturnTrackingEvent
        fields = ["status", "timestamp"]


class ReturnOrderSerializer(serializers.ModelSerializer):
    courier_partner = CourierPartnerSerializer(read_only=True)
    tracking_events = ReturnTrackingEventSerializer(many=True, read_only=True)

    class Meta:
        model = ReturnOrder
        fields = [
            "id", "order", "product", "return_type", "status",
            "reason", "courier_partner", "tracking_id",
            "initiated_by", "initiated_at", "updated_at",
            "tracking_events"
        ]

class ClaimSerializer(serializers.ModelSerializer):
    order_id = serializers.PrimaryKeyRelatedField(
        queryset=Order.objects.all(), source="order"
    )
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source="product"
    )
    return_id = serializers.SerializerMethodField()


    class Meta:
        model = Claim
        fields = (
            "id",
            "user",
            "order_id",    
            "product_id",
            "claim_type",
            "description",
            "status",
            "created_at",
            "updated_at",
            "return_id",
        )
        read_only_fields = ("id", "status", "created_at", "updated_at")

    def get_return_id(self, obj):
        if obj.claim_type == "replacement":
            return obj.id
        return None


class InventorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "stock_quantity", "is_active", "status", "price"]

class BulkInventoryUpdateSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    stock_quantity = serializers.IntegerField()      




class BulkImageUploadItemSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = BulkImageUploadItem
        fields = ["id", "image", "original_file_name", "status", "reason", "product_image", "created_at", "updated_at"]

    def get_image(self, obj):
        request = self.context.get("request")
        if obj.stored_file:
            return request.build_absolute_uri(obj.stored_file.url)
        return None


class BulkImageUploadSerializer(serializers.ModelSerializer):
    items = BulkImageUploadItemSerializer(many=True, read_only=True)

    class Meta:
        model = BulkImageUpload
        fields = ["upload_id", "created_by", "created_at", "status", "total_files", "processed_files", "items", "result", "error_message"]
        read_only_fields = fields
class ProductCreateSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), write_only=True)
    subcategory = serializers.PrimaryKeyRelatedField(queryset=SubCategory.objects.all(), write_only=True, required=False, allow_null=True)

    # For output
    category_obj = CategorySerializer(read_only=True, source='category')
    subcategory_obj = SubCategorySerializer(read_only=True, source='subcategory')

    class Meta:
        model = Product
        fields = '__all__'

    def create(self, validated_data):
        # Pop related objects
        category = validated_data.pop('category', None)
        subcategory = validated_data.pop('subcategory', None)

        # Vendor can come from request OR from validated_data (Celery path)
        vendor = None
        if 'request' in self.context:
            try:
                vendor = self.context['request'].user.vendor_profile
            except Exception:
                pass
        if not vendor:
            vendor = validated_data.pop('vendor', None)

        if not vendor:
            raise serializers.ValidationError("Vendor is required.")

        product_data = validated_data.copy()
        product_data['vendor'] = vendor
        if category:
            product_data['category'] = category
        if subcategory:
            product_data['subcategory'] = subcategory

        return Product.objects.create(**product_data)

class CatalogUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = CatalogUpload
        fields = [
            "id",
            "user",
            "upload_type",
            "file",
            "category",
            "subcategory",
            "file_id",
            "rows",
            "qc_status",
            "created_at",
        ]
        read_only_fields = ["id", "rows", "qc_status", "created_at"]


class WarehouseJoinSerializer(serializers.ModelSerializer):
    class Meta:
        model = WarehouseJoin
        fields = "__all__"


class WarehouseCallbackRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = WarehouseCallbackRequest
        fields = "__all__"


class InfluencerProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = InfluencerProfile
        fields = [
            "username",
            "email",
            "platforms",
            "is_opted_in",
            "followers_count",
            "reach_score",
            "engagement_rate",
            "last_synced",
        ]
        read_only_fields = ["username", "email", "last_synced"]

class CampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = "__all__"


class CampaignCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = [
            "name", "objective", "daily_budget", "total_budget",
            "start_date", "end_date", "targeting", "bid_type", 
            "bid_amount", "products"
        ]



class PromotionEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = PromotionEvent
        fields = "__all__"


class ParticipationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participation
        fields = "__all__"


class FlexiGrowthOfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = FlexiGrowthOffer
        fields = "__all__"


class DailyDealSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyDeal
        fields = "__all__"


class FlashEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = FlashEvent
        fields = "__all__"


class InstantCashRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = InstantCashRequest
        fields = ["id", "amount_requested", "purpose", "status", "created_at"]
        read_only_fields = ["id", "status", "created_at"]

    def validate_amount_requested(self, value):
        if value <= 0:
            raise serializers.ValidationError("Requested amount must be greater than 0.")
        if value > 50000:  # example cap
            raise serializers.ValidationError("Maximum allowed instant cash is ₹50,000.")
        return value


class InstantCashRequestSerializer(serializers.ModelSerializer):
    decided_by = serializers.SerializerMethodField()

    class Meta:
        model = InstantCashRequest
        fields = ["id", "amount_requested", "purpose", "status", "admin_note", "decided_by", "decided_at", "created_at"]

    def get_decided_by(self, obj):
        return obj.decided_by.username if obj.decided_by else None



class WarehouseSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=15)
    city = serializers.CharField(max_length=100)
    name = serializers.CharField(max_length=255)
    pin = serializers.CharField(max_length=10)
    address = serializers.CharField()
    country = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    registered_name = serializers.CharField(max_length=255)
    return_address = serializers.CharField()
    return_pin = serializers.CharField(max_length=10)
    return_city = serializers.CharField(max_length=100)
    return_state = serializers.CharField(max_length=100)
    return_country = serializers.CharField(max_length=100)
    return_pin = serializers.CharField(max_length=10)
    return_city = serializers.CharField(max_length=100)
    return_state = serializers.CharField(max_length=100)
    return_country = serializers.CharField(max_length=100)



class ProductReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)  # show username instead of id

    class Meta:
        model = ProductReview
        fields = ['id', 'user', 'product', 'order_item', 'rating', 'comment', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
