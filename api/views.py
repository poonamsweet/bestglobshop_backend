from .serializers import *
from .models import *
import logging
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework import viewsets, status
from rest_framework.exceptions import PermissionDenied
import razorpay
from django.contrib.auth import login
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework import generics
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import permissions
from django.contrib.auth.hashers import check_password
from django.db import transaction
from rest_framework import exceptions
logger = logging.getLogger(__name__)
from .firebase import verify_firebase_token
from django.conf import settings 
from django.views import View
from django.http import JsonResponse
from django.shortcuts import render
from django.db import transaction, IntegrityError
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import random
import string
from django.core.mail import send_mail
from .models import EmailOTP, OrderItem, Order
import json
from django.contrib.auth.hashers import make_password
from django.db.models import Sum, Count, Q
from rest_framework.generics import ListAPIView
import requests
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .tasks import send_admin_email,process_bulk_upload_task, process_bulk_upload_sync, CELERY_AVAILABLE, process_bulk_catalog
from django.http import HttpResponse
import csv
from reportlab.pdfgen import canvas
from io import BytesIO
from django.core.exceptions import ObjectDoesNotExist

from django.db.models import Count, Q, F
from django.db.models import Avg, Min, Max, Count
from django.utils import timezone
from django.db.models.functions import TruncMonth
from api.permissions import IsVendor
from django.db.models import Prefetch
import uuid
from django.core.files.base import ContentFile
from django.shortcuts import get_object_or_404
from datetime import date, timedelta
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.exceptions import ValidationError, NotFound

User = get_user_model()
razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

# import ListAPIView
###--- this is for the welcome admin backend page in place of 404 error page when debug is false--------####
class AdminWelcomeView(View):
    def get(self, request, *args, **kwargs):
        if not settings.DEBUG:
            return render(request, 'adminpage.html')
        return JsonResponse({"detail": "Not found."}, status=404)

# User Profile Register and Detail View
# class UserProfileRegisterViewSet(APIView):
#     permission_classes = [AllowAny]

#     def post(self, request):
#         email = request.data.get('email')

#         # Check if email exists in UserProfile
#         if UserProfile.objects.filter(same=email).exists():
#             return Response({"error": "This email already exists "}, status=status.HTTP_400_BAD_REQUEST)

#         # # Check if email exists in User model
#         # if User.objects.filter(email=email).exists():
#         #     return Response({"error": "This email is already associated with a user account"}, status=status.HTTP_400_BAD_REQUEST)

#         serializer = UserProfileSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserProfileRegisterViewSet(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        email = request.data.get('email')
        username = request.data.get('username')
        print(email)
        if email and UserProfile.objects.filter(same=email).exists():
            error_message = "This email already exists"
            print(error_message)  # Print error in console for debugging
            return Response({"error": error_message}, status=status.HTTP_400_BAD_REQUEST)

        # Check if the username exists in User model
        if User.objects.filter(username=username).exists():
            error_message = "This username is already taken"
            print(error_message)  # Print error in console
            return Response({"error": error_message}, status=status.HTTP_400_BAD_REQUEST)

        serializer = UserProfileSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileDetailView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        user_profile = request.user.profile  # Assuming a one-to-one relation
        serializer = UserProfileSerializer(user_profile)
        return Response(serializer.data)

    # def put(self, request):
    #     # Extract data from the request
    #     user_data = request.data.get('user', {})
    #     User_name = user_data.get('username', request.user.username)
    #     First_name = user_data.get('first_name', request.user.first_name)  # Retain old value if missing
    #     Last_name = user_data.get('last_name', request.user.last_name)
    #     Email = user_data.get('email', request.user.email)
        
        

    #     profile_data = {
    #         'bio': request.data.get('bio'),
    #         'phone_number': request.data.get('phone_number'),
    #         'date_of_birth': request.data.get('date_of_birth'),
    #     }

        
    #     user = request.user
    #     # user_profile_id=user.id
    #     try:
    #         user = User.objects.get(profile__id=user.id)  # Use related_name 'profile' to access UserProfile
    #         print("User Details:")
    #         print(f"User ID: {user.id}")
    #         print(f"Username: {user.username}")
    #         print(f"Email: {user.email}")
    #         print(f"First Name: {user.first_name}")
    #         print(f"Last Name: {user.last_name}")
    #     except User.DoesNotExist:
    #         print("No user found with the given UserProfile ID.")


    #     User.objects.filter(id=user.id).update(
    #         username=User_name,
    #         first_name=First_name,
    #         last_name=Last_name,
    #         email=Email,
    #     )

    #     # Now update the UserProfile model fields (bio, phone_number, date_of_birth)
    #     profile_data = {k: v for k, v in profile_data.items() if v is not None}
    #     user_profile = request.user.profile
    #     # Use the serializer to update the UserProfile instance
    #     serializer = ProfileUpdateSerializer(user_profile, data=profile_data, partial=True)

    #     if serializer.is_valid():
    #         serializer.save()
    #           # Save updated user profile data
    #         return Response(serializer.data)

    #     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    


    def put(self, request):
        # Extract data from the request
        user_data = request.data.get('user', {})
        User_name = user_data.get('username', request.user.username)
        First_name = user_data.get('first_name', request.user.first_name)
        Last_name = user_data.get('last_name', request.user.last_name)
        Email = user_data.get('email', request.user.email)

        profile_data = {
            'bio': request.data.get('bio'),
            'phone_number': request.data.get('phone_number'),
            'date_of_birth': request.data.get('date_of_birth'),
        }

        # Update the User model with new values
        user = request.user
        user.username = User_name
        user.first_name = First_name
        user.last_name = Last_name
        user.email = Email
        user.save()

        # Update the UserProfile model fields (bio, phone_number, date_of_birth)
        profile_data = {k: v for k, v in profile_data.items() if v is not None}
        user_profile = request.user.profile
        serializer = ProfileUpdateSerializer(user_profile, data=profile_data, partial=True)

        if serializer.is_valid():
            serializer.save()

            # Prepare the response data
            response_data = {
                "user": {
                    "username": user.username,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "email": user.email
                },
                "bio": user_profile.bio,
                "phone_number": user_profile.phone_number,
                "date_of_birth": user_profile.date_of_birth
            }

            return Response(response_data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def patch(self, request):
        # Partial update logic for profile, including profile picture
        profile_data = {
            'profile_picture': request.data.get('profile_picture')  # Handle profile picture upload
        }

        user_profile = request.user.profile
        # Use the UserProfileSerializer to validate and update the UserProfile instance
        serializer = UserProfileSerializer(user_profile, data=profile_data, partial=True)

        if serializer.is_valid():
            serializer.save()  # Save the updated user profile data

            # Now, return only the profile fields using ProfileSerializer
            profile_response_serializer = ProfileSerializer(user_profile)
            return Response(profile_response_serializer.data)  # Return only profile data

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
# class UserProfileDetailView(APIView):
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         user_profile = request.user.profile
#         serializer = UserProfileSerializer(user_profile)
#         return Response(serializer.data)

#     # PUT method to update the user's profile
#     def put(self, request):
#         print("Incoming data:", request.data)  # Debugging

#         # Extract and clean the fields for UserProfile (bio, phone_number, date_of_birth)
#         profile_data = {
#             'bio': request.data.get('bio'),
#             'phone_number': request.data.get('phone_number'),
#             'date_of_birth': request.data.get('date_of_birth'),
#         }

#         # Remove any keys that have None value (optional)
#         profile_data = {k: v for k, v in profile_data.items() if v is not None}

#         # Get the user's profile
#         user_profile = request.user.profile

#         # Update the UserProfile model (bio, phone_number, date_of_birth)
#         serializer = UserProfileSerializer(user_profile, data=profile_data, partial=True)

#         if serializer.is_valid():
#             serializer.save()  # Save updated profile data
#             return Response(serializer.data)

#         # If serializer is invalid, return errors
#         print("Errors:", serializer.errors)  # Debugging
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# class SellerRegisterViewSet(APIView):
#     permission_classes = [AllowAny]
    
#     def post(self, request):
#         serializer = VendorProfileSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


#####---------------- working start from the joining of the code(seller api's)--------- ######      
# class SendOTPView(APIView):
class SendOTPView(APIView):
    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({'error': 'Email is required'}, status=400)
        if VendorProfile.objects.filter(email=email).exists():
            return Response({'error': 'Email already exists'}, status=400)
        otp = str(random.randint(100000, 999999))
        EmailOTP.objects.update_or_create(email=email, defaults={
            'otp': otp,
            # 'registration_data': None
        })
        # Render HTML email template with context
        html_content = render_to_string('emails/otp_email.html', {
            'otp': otp,
            'email': email,
            'site_name': 'BestGlobeShop',
            'support_email': 'contact@bestglobeshop.com'
        })
        text_content = strip_tags(html_content)
        # Create email message
        subject = 'Verify Your Email - BestGlobeShop'
        from_email = settings.DEFAULT_FROM_EMAIL
        to_email = [email]
        msg = EmailMultiAlternatives(subject, text_content, from_email, to_email)
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        return Response({'message': 'OTP sent successfully'}, status=200)

### varify otp 
class VerifyOTPView(APIView):
    def post(self, request):
        email = request.data.get('email')
        otp = request.data.get('otp')
        if not email or not otp:
            return Response({'error': 'Email and OTP are required'}, status=400)
        try:
            otp_obj = EmailOTP.objects.get(email=email)
        except EmailOTP.DoesNotExist:
            return Response({'error': 'Invalid OTP or Email'}, status=400)
        if not otp_obj.is_valid():
            otp_obj.delete()
            return Response({'error': 'OTP expired. Please request a new one.'}, status=400)
        if otp_obj.otp != otp:
            return Response({'error': 'Incorrect OTP'}, status=400)
        otp_obj.verified = True
        otp_obj.save()
        return Response({'message': 'OTP verified successfully. Please proceed with seller registration.'}, status=200)

##seller registration & its giving the access token
class SellerRegisterView(APIView):
    permission_classes = [AllowAny]
    # ✅ Phone-based registration via Firebase
    def post(self, request):
        id_token = request.data.get('id_token')
        if not id_token:
            return Response({'error': 'Firebase ID token is required.'}, status=status.HTTP_400_BAD_REQUEST)
        decoded_token = verify_firebase_token(id_token)
        if not decoded_token:
            return Response({'error': 'Invalid Firebase ID token.'}, status=status.HTTP_400_BAD_REQUEST)
        phone_number = decoded_token.get('phone_number')
        if not phone_number:
            return Response({'error': 'Phone number not found in token.'}, status=status.HTTP_400_BAD_REQUEST)
        username = phone_number
        email = request.data.get('email')
        if not email:
            return Response({'error': 'Email ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if User.objects.filter(email=email).exists() or VendorProfile.objects.filter(email=email).exists():
            return Response({'error': 'Email already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        if request.data.get('business_phone') != phone_number:
            return Response({'error': 'Business phone must match verified phone number.'}, status=status.HTTP_400_BAD_REQUEST)
        gst_no = request.data.get('GST_No', None)
        try:
            with transaction.atomic():
                if User.objects.filter(username=username).exists():
                    return Response({'error': 'Username already exists.'}, status=status.HTTP_400_BAD_REQUEST)
                if VendorProfile.objects.filter(business_phone=phone_number).exists():
                    return Response({'error': 'Business phone number already registered.'}, status=status.HTTP_400_BAD_REQUEST)
                data = request.data.copy()
                data['username'] = username
                data['is_approved'] = False  # seller to require admin approval
                if gst_no is not None:
                    data['gst_no'] = gst_no
                serializer = VendorProfileSerializer(data=data)
                if serializer.is_valid():
                    vendor_profile = serializer.save()
                    user = vendor_profile.user
                    ###### ✅ Notify admins about new seller registration for approval
                    admin_emails = list(User.objects.filter(is_superuser=True, is_active=True).values_list('email', flat=True))
                    full_name = f"{user.first_name} {user.last_name}".strip() or vendor_profile.business_name
                    send_mail(
                        subject='[Approval Required] New Seller Registration',
                        message=f'''Dear Admin,
                                    A new seller has registered and requires your approval.
                                    Business Name: {vendor_profile.business_name}
                                    Seller Email: {vendor_profile.email}
                                    Phone Number: {vendor_profile.business_phone}
                                    Please review and approve the seller in the admin panel.
                                    Regards,
                                    BestGlobeShop Notification System
                                    ''',
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=admin_emails,
                        fail_silently=False
                    )
                    # Generate JWT tokens
                    refresh = RefreshToken.for_user(user)
                    access_token = str(refresh.access_token)
                    refresh_token = str(refresh)
                    response_data = {
                        "message": "Seller registered successfully." if vendor_profile.is_approved else "Seller registered successfully. Waiting for admin approval.",
                        "vendor_id": vendor_profile.id,
                        "username": username,
                        "business_phone": phone_number,
                        "business_name": request.data.get("business_name"),
                        "email": email,
                        "gst_no": gst_no,
                        "is_approved": vendor_profile.is_approved,
                        "access": access_token,
                        "refresh": refresh_token
                    }
                    return Response(response_data, status=status.HTTP_201_CREATED if vendor_profile.is_approved else status.HTTP_202_ACCEPTED)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except IntegrityError:
            return Response({'error': 'Registration failed. Please try again.'}, status=status.HTTP_400_BAD_REQUEST)








class SellerLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        id_token = request.data.get("id_token")
        email = request.data.get("email")
        otp = request.data.get("otp")

        # ✅ Phone-based login
        if id_token:
            decoded_token = verify_firebase_token(id_token)
            if not decoded_token:
                return Response({"error": "Invalid Firebase ID token."}, status=400)

            phone_number = decoded_token.get("phone_number")
            if not phone_number:
                return Response({"error": "Phone number not found in token."}, status=400)

            try:
                user = User.objects.get(username=phone_number)
                vendor_profile = user.vendor_profile
                refresh = RefreshToken.for_user(user)
                return Response({
                    "message": "Login successful.",
                    "vendor_id": vendor_profile.id,
                    "username": user.username,
                    "email": vendor_profile.email,
                    "business_name": vendor_profile.business_name,
                    "access": str(refresh.access_token),
                    "refresh": str(refresh)
                }, status=status.HTTP_200_OK)
            except User.DoesNotExist:
                return Response({"error": "User does not exist."}, status=status.HTTP_404_NOT_FOUND)
            except VendorProfile.DoesNotExist:
                return Response({"error": "Vendor profile does not exist."}, status=status.HTTP_404_NOT_FOUND)

        elif email and not otp:
            # Step 1: Send OTP
            otp = str(random.randint(100000, 999999))
            EmailOTP.objects.update_or_create(email=email, defaults={
                'otp': otp,
            })

            html_content = render_to_string('emails/otp_email.html', {
            'otp': otp,
            'email': email,
            'site_name': 'BestGlobeShop',
            'support_email': 'contact@bestglobeshop.com'
            })
            text_content = strip_tags(html_content)
            # Create email message
            subject = 'Seller otp Login - BestGlobeShop'
            from_email = settings.DEFAULT_FROM_EMAIL
            to_email = [email]
            msg = EmailMultiAlternatives(subject, text_content, from_email, to_email)
            msg.attach_alternative(html_content, "text/html")
            msg.send()
            return Response({'message': 'OTP sent successfully'}, status=200)

            return Response({"message": f"OTP sent successfully to {email}"}, status=200)
        elif email and otp:
            # Step 2: Verify OTP and Login
            try:
                otp_obj = EmailOTP.objects.get(email=email)
            except EmailOTP.DoesNotExist:
                return Response({"error": "Invalid OTP or Email"}, status=400)

            if not otp_obj.is_valid():
                otp_obj.delete()
                return Response({"error": "OTP expired. Please request a new one."}, status=400)

            if otp_obj.otp != otp:
                return Response({"error": "Incorrect OTP"}, status=400)

            otp_obj.delete()  # ✅ OTP one-time use

            # 🔹 Get or Create VendorProfile + User
            try:
                vendor_profile = VendorProfile.objects.get(email=email)
                user = vendor_profile.user
            except VendorProfile.DoesNotExist:
                user = User.objects.create_user(
                    username=email.split("@")[0],
                    email=email,
                    password=None
                )
                vendor_profile = VendorProfile.objects.create(
                    user=user,
                    email=email,
                    business_name="New Business"
                )

            refresh = RefreshToken.for_user(user)
            return Response({
                "message": "Login successful.",
                "vendor_id": vendor_profile.id,
                "username": user.username,
                "business_name": vendor_profile.business_name,
                "access": str(refresh.access_token),
                "refresh": str(refresh)
            }, status=status.HTTP_200_OK)

        return Response({"error": "Provide either id_token for phone login OR email (with/without otp)."}, status=400)



# ✅ Seller dashboard       
class SellerDashboardAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        vendor = request.user.vendor_profile
        # Total Sales
        total_sales = (
            OrderItem.objects.filter(
                product__vendor=vendor,
                order__order_status=Order.OrderStatus.DELIVERED
            ).aggregate(total=Sum('final_price'))['total'] or 0
        )
        # Total Orders
        total_orders = (
            OrderItem.objects.filter(product__vendor=vendor)
            .values('order').distinct().count()
        )
        # Pending Shipments
        pending_shipments = (
            OrderItem.objects.filter(
                product__vendor=vendor,
                order__order_status__in=[
                    Order.OrderStatus.PENDING,
                    Order.OrderStatus.PROCESSING
                ]
            ).count()
        )
        # Payouts
        payouts = total_sales
         # ---- Active Products ----
        active_products = Product.objects.filter(vendor=vendor, is_active=True).count()
         # ---- Low Stock ----
        LOW_STOCK_THRESHOLD = 5  # you can make this configurable
        low_stock_qs = Product.objects.filter(vendor=vendor, stock_quantity__lte=LOW_STOCK_THRESHOLD)
        low_stock_count = low_stock_qs.count()
        low_stock_sample = list(
            low_stock_qs.values("id", "name", "stock_quantity")[:5]
        )
        # Recent Orders (with product info and total sold per product)
        recent_orders_qs = (
            OrderItem.objects.filter(product__vendor=vendor)
            .select_related('order', 'product', 'order__user')
            .order_by('-order__created_at')[:5]
        )
        recent_orders = []
        for item in recent_orders_qs:
            total_sold = (
                OrderItem.objects.filter(product=item.product)
                .aggregate(sold=Sum('quantity'))['sold'] or 0
            )

            recent_orders.append({
                "orderId": f"ORD-{item.order.id:03d}",
                "customerName": item.order.user.user.username if item.order.user and item.order.user.user else "",
                "status": item.order.order_status,
                "amount": item.final_price,
                "orderDate": item.order.created_at,
                "productId": item.product.id,
                "productName": item.product.name,
                "totalSold": total_sold,
                             
            })
        # Best Selling Products
        best_selling_qs = (
            OrderItem.objects.filter(product__vendor=vendor)
            .values('product__id', 'product__name')
            .annotate(total_sold=Sum('quantity'))
            .order_by('-total_sold')[:5]
        )
        best_selling_products = [
            {
                "productId": item['product__id'],
                "productName": item['product__name'],
                "totalSold": item['total_sold'],
            }
            for item in best_selling_qs
        ]
        return Response({
            "totalSales": total_sales,
            "totalOrders": total_orders,
            "pendingShipments": pending_shipments,
            "payouts": payouts,
            "recentOrders": recent_orders,
            "bestSellingProducts": best_selling_products,
            "active_products":active_products,
            "low_stock":low_stock_sample
        })

### seller profile ---
# class SellerProfileDetailView(APIView):
#     permission_classes = [IsAuthenticated]
#     def get(self, request):
#         vendor_profile = request.user.vendor_profile
#         serializer = VendorProfileSerializer(vendor_profile)
#         return Response(serializer.data)
#     def put(self, request):
#         vendor_profile = request.user.vendor_profile
#         serializer = VendorProfileSerializer(vendor_profile, data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#     def patch(self, request):
#         vendor_profile = request.user.vendor_profile
#         serializer = VendorProfileSerializer(vendor_profile, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class SellerPersonalInfoViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
    def retrieve(self, request):
        try:
            profile = request.user.vendor_profile
            bank = profile.bank_detail
            data = {
                "business_logo": profile.business_logo.url if profile.business_logo else None,
                "business_phone": profile.business_phone,
                "email": profile.email,
                "full_name": f"{request.user.first_name} {request.user.last_name}",
                "bank_name": bank.bank_name,
                "account_number": bank.account_number,
                "ifsc_code": bank.ifsc_code,
                "full_name": request.user.username,
                "is_approved": profile.is_approved
                # "bank_holder_name": bank.bank_holder_name
            }
            return Response(data)
        except Exception as e:
            return Response({'error': str(e)}, status=400)
    def update(self, request):
            profile = request.user.vendor_profile
            


            # --- Update Vendor Profile ---
            profile.business_logo = request.data.get("business_logo", profile.business_logo)
            profile.business_phone = request.data.get("business_phone", profile.business_phone)
            profile.email = request.data.get("email", profile.email)
            profile.save()

            # --- Update User Info ---
            request.user.first_name = request.data.get("first_name", request.user.first_name)
            request.user.last_name = request.data.get("last_name", request.user.last_name)
            request.user.username = request.data.get("full_name", request.user.username)
            request.user.save()

            # --- Update or Create VendorBankDetail ---
            try:
                bank = profile.bank_detail  # fetch existing OneToOne
            except VendorBankDetail.DoesNotExist:
                bank = VendorBankDetail(vendor=profile)  # create only if missing

            # ✅ Update fields only if sent, otherwise keep old values
            if "account_holder_name" in request.data:
                bank.account_holder_name = request.data["account_holder_name"]
            if "account_number" in request.data:
                bank.account_number = request.data["account_number"]
            if "ifsc_code" in request.data:
                bank.ifsc_code = request.data["ifsc_code"]
            if "bank_name" in request.data:
                bank.bank_name = request.data["bank_name"]

            bank.save()

            # --- Prepare Response ---
            response_data = {
                "business_logo": profile.business_logo.url if profile.business_logo else None,
                "business_phone": profile.business_phone,
                "email": profile.email,
                "first_name": request.user.first_name,
                "last_name": request.user.last_name,
                "username": request.user.username,
                "account_holder_name": bank.account_holder_name,
                "account_number": bank.account_number,
                "ifsc_code": bank.ifsc_code,
                "bank_name": bank.bank_name,
                
            }

            return Response({
                "data": response_data,
                "message": "Personal info updated successfully.",
                "status": 200
            })
    
    def delete(self, request):
        """Soft delete: mark profile as pending_deletion (admin approval needed)."""
        try:
            profile = request.user.vendor_profile
            profile.pending_deletion = True
            profile.save()
            return Response({
                "message": "Deletion request submitted. Waiting for admin approval.",
                "status": 200
            })
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found"}, status=404)


class SellerStoreDetailViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def retrieve(self, request):
        profile = request.user.vendor_profile
        data = {
            "business_name": profile.business_name,
            "business_description": profile.business_description,
            "business_address": profile.business_address,
            # Add category if you have it
        }
        return Response(data)

    def update(self, request):
        profile = request.user.vendor_profile
        profile.business_name = request.data.get("business_name", profile.business_name)
        profile.business_description = request.data.get("business_description", profile.business_description)
        profile.business_address = request.data.get("business_address", profile.business_address)
        profile.save()
        return Response({"detail": "Store details updated."})
    
    def delete(self, request, *args, **kwargs):
        """Soft delete: mark store for deletion (needs admin approval)."""
        try:
            profile = request.user.vendor_profile
            profile.pending_deletion = True   # ✅ Make sure you have this field in your VendorProfile model
            profile.save()
            return Response({
                "message": "Store deletion request submitted. Waiting for admin approval.",
                "status": 200
            })
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found"}, status=404)
    
    

class SellerBankDetailViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def retrieve(self, request):
        try:
            bank = request.user.vendor_profile.bank_detail
            serializer = VendorBankDetailSerializer(bank)
            return Response(serializer.data)
        except VendorBankDetail.DoesNotExist:
            return Response({"detail": "No bank details found."}, status=404)

    # def create(self, request):
    #     profile = request.user.vendor_profile
    #     serializer = VendorBankDetailSerializer(data=request.data)
    #     if serializer.is_valid():
    #         serializer.save(vendor=profile)
    #         return Response(serializer.data, status=201)
    #     return Response(serializer.errors, status=400)

    # my changes
    def create(self, request):
        profile = request.user.vendor_profile
        bank, created = VendorBankDetail.objects.get_or_create(vendor=profile)
        
        serializer = VendorBankDetailSerializer(bank, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201 if created else 200)
        return Response(serializer.errors, status=400)

    def update(self, request):
        profile = request.user.vendor_profile
        bank, created = VendorBankDetail.objects.get_or_create(vendor=profile)
        serializer = VendorBankDetailSerializer(bank, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)


    def destroy(self, request):
        try:
            bank = request.user.vendor_profile.bank_detail
            bank.delete()
            return Response(status=204)
        except VendorBankDetail.DoesNotExist:
            return Response({"detail": "No bank details found."}, status=404)
      
# seller order view
class SellerOrderViewSet(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        vendor = request.user.vendor_profile
        # Get all order items for this vendor
        order_items = OrderItem.objects.filter(product__vendor=vendor).select_related('order', 'product', 'order__user')
        # Summary calculations
        total_orders = order_items.values('order').distinct().count()
        pending_orders = order_items.filter(order__order_status=Order.OrderStatus.PENDING).values('order').distinct().count()
        completed_orders = order_items.filter(order__order_status=Order.OrderStatus.DELIVERED).values('order').distinct().count()
        total_revenue = order_items.filter(order__order_status=Order.OrderStatus.DELIVERED).aggregate(total=Sum('final_price'))['total'] or 0

        # Order list for table
        orders_data = []
        for item in order_items.order_by('-order__created_at'):
            orders_data.append({
                "orderId": f"ORD{item.order.id:03d}",
                "customer": item.order.user.user.username if item.order.user and item.order.user.user else "",
                "product": item.product.name if item.product else "",
                "amount": item.final_price,
                "status": item.order.order_status,
                "date": item.order.created_at.date(),
                "actions": f"/seller/orders/{item.order.id}/"  # or any detail URL pattern
            })

        response_data = {
            "summary": {
                "totalOrders": total_orders,
                "pendingOrders": pending_orders,
                "completedOrders": completed_orders,
                "totalRevenue": total_revenue
            },
            "orders": orders_data
        }
        return Response({
            # "status": 200,
            # "message": "Success",
            "data": response_data
        }, status=200)
    def put(self, request, pk):
        vendor = request.user.vendor_profile
        try:
            order_item = OrderItem.objects.get(pk=pk, product__vendor=vendor)
        except OrderItem.DoesNotExist:
            return Response({
                "status": 404,
                "message": "Order item not found.",
                "data": None
            }, status=404)
        serializer = SellerOrderItemSerializer(order_item, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "status": 200,
                "message": "Order item updated successfully.",
                "data": serializer.data
            })
        return Response({
            "status": 400,
            "message": "Invalid data.",
            "data": serializer.errors
        }, status=400)

    def patch(self, request, pk):
        vendor = request.user.vendor_profile
        try:
            order_item = OrderItem.objects.get(pk=pk, product__vendor=vendor)
        except OrderItem.DoesNotExist:
            return Response({
                "status": 404,
                "message": "Order item not found.",
                "data": None
            }, status=404)
        serializer = SellerOrderItemSerializer(order_item, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "status": 200,
                "message": "Order item partially updated successfully.",
                "data": serializer.data
            })
        return Response({
            "status": 400,
            "message": "Invalid data.",
            "data": serializer.errors
        }, status=400)

#favourite product api view
class AddToFavouriteProductAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            user_profile = request.user.profile
        except UserProfile.DoesNotExist:
            return Response({'error': 'User has no profile.'}, status=404)
        favourites = FavouriteProduct.objects.filter(user=user_profile)
        serializer = FavouriteProductSerializer(favourites, many=True)
        return Response(serializer.data, status=200)

    def post(self, request):
            product_id = request.data.get('product_id')
            product_type = request.data.get('product_type', 'product')  # default to 'product'
            if not product_id:
                return Response({'error': 'Product ID is required.'}, status=400)
            user_profile = request.user.profile

            try:
                if product_type == "auction":
                    product = AuctionProduct.objects.get(id=product_id)
                    favourite, _ = FavouriteProduct.objects.get_or_create(user=user_profile, auction_product=product)
                    product_data = {"id": product.id, "name": product.name, "price": str(product.current_bid or product.starting_bid)}

                elif product_type == "new":
                    product = Product.objects.get(id=product_id)
                    favourite, _ = FavouriteProduct.objects.get_or_create(user=user_profile, product=product)
                    product_data = {"id": product.id, "name": product.name, "price": str(product.price)}

                elif product_type == "old":
                    product = OldProduct.objects.get(id=product_id)
                    favourite, _ = FavouriteProduct.objects.get_or_create(user=user_profile, old_product=product)
                    product_data = {"id": product.id, "name": product.name, "price": str(product.price)}

                elif product_type == "medicine":
                    product = MedicineProduct.objects.get(id=product_id)
                    favourite, _ = FavouriteProduct.objects.get_or_create(user=user_profile, medicine_product=product)
                    product_data = {"id": product.id, "name": product.name, "price": str(product.price)}

                elif product_type == "grocery":
                    product = GroceryProduct.objects.get(id=product_id)
                    favourite, _ = FavouriteProduct.objects.get_or_create(user=user_profile, grocery_product=product)
                    product_data = {"id": product.id, "name": product.name, "price": str(product.price)}

                else:
                    return Response({'error': f'Unsupported product_type "{product_type}"'}, status=400)

            except Exception:
                return Response({'error': f'{product_type.capitalize()} product not found.'}, status=404)
            response_data = {
                    "id": favourite.id,
                    "product": product_data,
                    "created_at": favourite.created_at,
                    "message": "Product added to favourites"
                }
            return Response(response_data, status=201)
    #return Response({'error': f'Unsupported product_type "{product_type}"'}, status=400)
 

    def delete(self, request):
        product_id = request.data.get('product_id')
        if not product_id:
            return Response({'error': 'Product ID is required.'}, status=400)
        user_profile = request.user.profile
        deleted, _ = FavouriteProduct.objects.filter(user=user_profile, product_id=product_id).delete()
        if deleted:
            return Response({'message': 'Product removed from favourites.'}, status=200)
        return Response({'error': 'Product not in favourites.'}, status=404)


class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        if serializer.instance.user != self.request.user:
            raise PermissionDenied("You can only update your own shipping address.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.user != self.request.user:
            raise PermissionDenied("You can only delete your own shipping address.")
        instance.delete()


# Category View
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

# SubCategory View
class SubCategoryViewSet(viewsets.ModelViewSet):
    queryset = SubCategory.objects.all()
    serializer_class = SubCategorySerializer
    permission_classes = [AllowAny]


class BrandViewSet(viewsets.ModelViewSet):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer
    permission_classes = [AllowAny]

class SizeViewSet(viewsets.ModelViewSet):
    queryset = Size.objects.all()
    serializer_class = SizeSerializer
    permission_classes = [AllowAny]

class ColorViewSet(viewsets.ModelViewSet):
    queryset = Color.objects.all()
    serializer_class = ColorSerializer
    permission_classes = [AllowAny]

class DimensionViewSet(viewsets.ModelViewSet):
    queryset = Dimension.objects.all()
    serializer_class = DimensionSerializer
    permission_classes = [AllowAny]


# Product View

class IsVendorOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow only vendors to create, update, or delete their own products.
    """
    def has_permission(self, request, view):
        # Allow anyone to read (GET, HEAD, OPTIONS)
        if request.method in permissions.SAFE_METHODS:
            return True
        # Only authenticated users (vendors) can create products
        return request.user.is_authenticated

    # def has_object_permission(self, request, view, obj):
    #     # Allow anyone to read (GET, HEAD, OPTIONS)
    #     if request.method in permissions.SAFE_METHODS:
    #         return True
    #     # Only the vendor who owns the product can update or delete it
    #     return obj.vendor.user == request.user

    #my changes
    def has_object_permission(self, request, view, obj):
        # Allow anyone to read (GET, HEAD, OPTIONS)
        if request.method in permissions.SAFE_METHODS:
            return True

        # If object is a Product → check vendor directly
        if hasattr(obj, "vendor"):
            return obj.vendor.user == request.user

        # If object is a ProductImage → check vendor via product
        if hasattr(obj, "product") and hasattr(obj.product, "vendor"):
            return obj.product.vendor.user == request.user

        return False

# seller product view
class SellerProductViewSet(viewsets.ModelViewSet):
    permission_classes = [IsVendor]
    parser_classes = [MultiPartParser, FormParser]
    allowed_types = {
        "old": OldProductSerializer,
        "new": ProductSerializerSeller,
        "medicine": MedicineProductSerializer,
        "grocery": GroceryProductSerializer,
    }
    model_classes = {
        "old": OldProduct,
        "new": Product,
        "medicine": MedicineProduct,
        "grocery": GroceryProduct,
    }

    def get_queryset(self):
        product_type = self.request.query_params.get('product_type')
        product_id = self.request.query_params.get('id')  # optional

        model_class = self.model_classes.get(product_type)
        if not model_class:
            return Product.objects.none()

        try:
            vendor_profile = self.request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return model_class.objects.none()  # User is not a vendor

        # 🔐 Filter products created by the logged-in vendor only
        queryset = model_class.objects.filter(vendor=vendor_profile)

        if product_id:
            queryset = queryset.filter(id=product_id)

        return queryset


    # get  product data              
    def list(self, request):
        product_type = request.query_params.get("product_type")
        serializer_class = self.allowed_types.get(product_type)
        queryset = self.get_queryset()
        model_class = self.model_classes.get(product_type)


        if not serializer_class or queryset is None:
            return Response(
                {"error": "The specified product type is not supported."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Filters
        is_approved_param = request.query_params.get("is_approved")
        min_price = request.query_params.get("min_price")
        max_price = request.query_params.get("max_price")
        search = request.query_params.get("search")
        sort_by = request.query_params.get("sort_by")  # "low", "high", "name", "availability"

        if is_approved_param is not None:
            queryset = queryset.filter(is_approved=is_approved_param.lower() == "true")
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(price__icontains=search))
        if sort_by == "low":
            queryset = queryset.order_by("price")
        elif sort_by == "high":
            queryset = queryset.order_by("-price")
        elif sort_by == "name":
            queryset = queryset.order_by("name")
        elif sort_by == "availability":
            queryset = queryset.order_by("-is_approved")

        # Prefetch related questions and answers to avoid N+1 queries
        queryset = queryset.prefetch_related(
                'questions__answer',
                'images', 'size', 'color'
            )
                            # Serialize
        serializer = serializer_class(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # get data by pk
    def retrieve(self, request, pk=None):
        product_type = request.query_params.get("product_type")
        serializer_class = self.allowed_types.get(product_type)
        model_class = self.model_classes.get(product_type)
        vendor = request.user.vendor_profile
        if not serializer_class or not model_class:
            return Response({ "error": "The specified product type is not supported. Please provide a valid product type."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            instance = model_class.objects.get(pk=pk)
        except model_class.DoesNotExist:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)
        # Serialize product base data
        serializer = serializer_class(instance)
        product_data = serializer.data
        # Fetch images based on product type
        if product_type == "old":
            images = instance.old_product_images.all()
        elif product_type == "grocery":
            images = instance.grocery_product_images.all()
        elif product_type == "medicine":
            images = instance.medicine_product_images.all()
        elif product_type == "auction":
            images = instance.auction_product_images.all()
        else:
            images = instance.images.all()
        return Response(product_data, status=status.HTTP_200_OK)
    

    def create(self, request, *args, **kwargs):
        product_type = request.data.get("product_type")
        serializer_class = self.allowed_types.get(product_type)
        model_class = self.model_classes.get(product_type)
        if not serializer_class:
            return Response({"error": "The specified product type is not supported. Please provide a valid product type."}, status=status.HTTP_400_BAD_REQUEST)
        data = request.data.copy()
        data['is_approved'] = False
        vendor = request.user.vendor_profile
        images = request.FILES.getlist('image')
        serializer = serializer_class(data=data)
        if serializer.is_valid():
            product = serializer.save(vendor=vendor)
            image_data = []
            # Save product images
            for image in images:
                if product_type == "old":
                    img = ProductImage.objects.create(old_product=product, image=image)
                elif product_type == "medicine":
                    img = ProductImage.objects.create(medicine_product=product, image=image)
                elif product_type == "grocery":
                    img = ProductImage.objects.create(grocery_product=product, image=image)
                else:
                    img = ProductImage.objects.create(product=product, image=image)
                #my changes    
                image_data.append({"id": img.id, "url": img.image.url})

            # Send email
            User = get_user_model()
            #admin_emails = list(User.objects(is_superuser=True).values_list('email'))
            #my changes
            admin_emails = list(User.objects.filter(is_superuser=True).values_list('email', flat=True))

            full_name = f"{vendor.user.first_name} {vendor.user.last_name}".strip()
            try:
                if admin_emails:
                    send_admin_email(
                        subject='[Approval Required] New Product Submitted',
                        message=f'''Dear Admin,
                                    A new product has been submitted and requires your approval.
                                    Product ID: {product.id}
                                    Product Name: {product.name}
                                    Submitted By: {full_name}
                                    Seller Email: {vendor.user.email}
                                    Please log in to the admin panel to review and approve the product.
                                    Regards,
                                    BestGlobeShop Team''',
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=admin_emails,
                        # fail_silently=False
                    )
                else:
                    print("⚠️ No active admin emails found.")
            except Exception as e:
                print("❌ Error sending admin email:", str(e))
            response_serializer = serializer_class(product)
            product_data = response_serializer.data
            product_data['images'] = image_data
            return Response({
                "message": "Product submitted successfully. Waiting for admin approval.",
                "product": product_data
            }, status=status.HTTP_201_CREATED)
        # Handle validation errors
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    # update product
    def update(self, request, *args, **kwargs):
        product_type = request.query_params.get("product_type")
        serializer_class = self.allowed_types.get(product_type)
        model_class = self.model_classes.get(product_type)
        if not serializer_class:
            return Response({"error": "The specified product type is not supported. Please provide a valid product type."}, status=status.HTTP_400_BAD_REQUEST)
        instance = self.get_object()
        data = request.data.copy()
        images = request.FILES.getlist('images')
        image_ids = request.data.get('image_ids')
        if isinstance(image_ids, str):
            image_ids = json.loads(image_ids)  # IDs of images to update
        vendor = request.user.vendor_profile
        serializer = serializer_class(instance, data=data, partial=True)
        if serializer.is_valid():
            updated_product = serializer.save(vendor=vendor)
            img_data = []
            # Update specific images if provided
            if images and image_ids:
                for image_id, image in zip(image_ids, images):
                    try:
                        # Ensure the image is associated with the correct product type
                        if product_type == "old":
                            product_image = ProductImage.objects.get(id=image_id, old_product=updated_product)
                        elif product_type == "medicine":
                            product_image = ProductImage.objects.get(id=image_id, medicine_product=updated_product)
                        elif product_type == "grocery":
                            product_image = ProductImage.objects.get(id=image_id, grocery_product=updated_product)
                        else:
                            product_image = ProductImage.objects.get(id=image_id, product=updated_product)
                        product_image.image = image
                        product_image.save()
                    except ProductImage.DoesNotExist:
                        return Response({'error': f'Image with ID {image_id} not found or not associated with the product.'}, status=status.HTTP_404_NOT_FOUND)
            # Prepare response data
            response_serializer = serializer_class(updated_product)
            product_data = response_serializer.data
            product_data['images'] = img_data
            return Response({"message": "Product updated successfully.", "product": product_data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    # delete product
    def destroy(self, request, pk=None):
        product_type = request.data.get("product_type") or request.query_params.get("product_type")
        model_class = self.model_classes.get(product_type)
        if not model_class:
            return Response({"error": "Invalid product type"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            instance = model_class.objects.get(pk=pk)
            instance.delete_requested = True
            instance.save()
            seller = instance.vendor.user
            full_name = f"{seller.first_name} {seller.last_name}".strip() or seller.username
            User = get_user_model()
             #my changes
            admin_emails = list(User.objects.filter(is_superuser=True).values_list('email', flat=True))
            send_mail(
                subject=f"[Deletion Request] {product_type.capitalize()} Product",
                message=f'''Dear Admin,
                        A seller has requested deletion of a {product_type} product.
                        Product ID: {instance.id}
                        Product Name: {instance.name}
                        Seller: {full_name}
                        Email: {seller.email}
                        Please log in to the admin panel and delete this product manually.
                        Regards,
                        BestGlobeShop Team
                        ''',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=admin_emails,
                fail_silently=False
            )
            return Response({"message": "Deletion request sent. Awaiting admin action."}, status=status.HTTP_202_ACCEPTED)
        except model_class.DoesNotExist:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)


#### AUCTION PRODUCT VIEWSET  BY ADMIN APPROVAL USING DJANGO SIGNALS ####
class AuctionProductViewSet(viewsets.ModelViewSet):
    queryset = AuctionProduct.objects.all()
    serializer_class = AuctionProductSerializer
    permission_classes = [IsVendorOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]

    def perform_create(self, serializer):
        serializer.save(vendor=self.request.user.vendor_profile)

    def list(self, request, *args, **kwargs):
        is_approved = request.query_params.get("is_approved")
        is_active = request.query_params.get("is_active")
        product_id = request.query_params.get("product_id")

        # Helper function to convert string to boolean
        def str_to_bool(value):
            return value.lower() in ['true', '1', 'yes']

        queryset = AuctionProduct.objects.all().prefetch_related(
            'questions__answer',
            'images'
        )

        if is_approved is not None:
            try:
                queryset = queryset.filter(is_approved=str_to_bool(is_approved))
            except Exception:
                return Response({"error": "Invalid value for is_approved. Use true or false."}, status=status.HTTP_400_BAD_REQUEST)

        if is_active is not None:
            try:
                queryset = queryset.filter(is_active=str_to_bool(is_active))
            except Exception:
                return Response({"error": "Invalid value for is_active. Use true or false."}, status=status.HTTP_400_BAD_REQUEST)

        if product_id is not None:
            try:
                product_id = int(product_id)
                queryset = queryset.filter(id=product_id)
            except ValueError:
                return Response({"error": "Invalid product_id. Must be an integer."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


    def retrieve(self, request, pk=None):
        try:
            instance = AuctionProduct.objects.get(pk=pk)
        except AuctionProduct.DoesNotExist:
            return Response({"error": "Auction product not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = self.serializer_class(instance)
        product_data = serializer.data
        images = instance.auction_product_images.all()
        return Response(product_data, status=status.HTTP_200_OK)
 
    ### CREATE AUCTION PRODUCT ####
    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        data['is_approved'] = False
        vendor = request.user.vendor_profile
        images = request.FILES.getlist('images')
        serializer = self.serializer_class(data=data)
        if serializer.is_valid(raise_exception=True):   # ✅ Validate first
            user = request.user  
            vendor = user.vendor_profile
            product = serializer.save(vendor=vendor)
            # Save product images
            image_data = []
            for image in images:
                product_image = ProductImage.objects.create(auction_product=product, image=image)
            # Send email from seller to admin's (only works if SMTP allows it)
            User = get_user_model()
            admin_emails = list(User.objects.filter(is_superuser=True, is_active=True).values_list('email', flat=True))
            send_mail(
                subject='[Approval Required] New Auction Product Submitted',
                message=f'''Dear Admin,
                            A new auction product has been submitted and requires your approval.
                            Product ID: {product.id}
                            Product Name: {product.name}
                            Submitted By: {vendor}
                            Seller Email: {vendor.user.email}
                            Please log in to the admin panel to review and approve the product.
                            Regards,
                            {vendor}
                            ''',
                from_email=settings.DEFAULT_FROM_EMAIL,  # 👈 Using seller's email as sender (may fail depending on SMTP)
                recipient_list= admin_emails,
                fail_silently=False
            )
            product_data = self.serializer_class(product).data
            product_data['images'] = image_data
            return Response({
                "message": "Auction product submitted successfully. Waiting for admin approval.",
                "product": product_data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    #### UPDATE METHOD WITH ADMIN APPROVAL
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        data = request.data.copy()
        images = request.FILES.getlist('images')
        image_ids = request.data.get('image_ids')
        if isinstance(image_ids, str):
            image_ids = json.loads(image_ids)
        vendor = request.user.vendor_profile
        serializer = self.serializer_class(instance, data=data, partial=True)
        if serializer.is_valid():
            updated_product = serializer.save(vendor=vendor)
            # Require admin approval after any update
            updated_product.is_approved = False
            updated_product.save()
            img_data = []
            # 1. Delete images not in the new image_ids list
            current_images = ProductImage.objects.filter(auction_product=updated_product)
            current_ids = set(img.id for img in current_images)
            new_ids = set(image_ids) if image_ids else set()
            to_delete = current_ids - new_ids
            ProductImage.objects.filter(id__in=to_delete, auction_product=updated_product).delete()
            # 2. Update images for provided IDs
            if images and image_ids:
                for image_id, image in zip(image_ids, images):
                    try:
                        product_image = ProductImage.objects.get(id=image_id, auction_product=updated_product)
                        if product_image.image and product_image.image.storage.exists(product_image.image.name):
                            product_image.image.delete(save=False)
                        product_image.image = image
                        product_image.save()
                        img_data.append({"id": product_image.id, "url": product_image.image.url})
                    except ProductImage.DoesNotExist:
                        return Response({'error': f'Image with ID {image_id} not found or not associated.'}, status=status.HTTP_404_NOT_FOUND)
            # 3. Add new images if more images are uploaded than IDs provided
            if images and len(images) > len(image_ids or []):
                extra_images = images[len(image_ids or []):]
                for image in extra_images:
                    new_img = ProductImage.objects.create(auction_product=updated_product, image=image)
                    img_data.append({"id": new_img.id, "url": new_img.image.url})
            # Prepare response
            product_data = self.serializer_class(updated_product).data
            product_data['images'] = img_data
            return Response({"message": "Auction product updated successfully. Waiting for admin approval.", "product": product_data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    ### DELETE PODUCT BY ADMIN APPROVal 
    def destroy(self, request, pk=None):
        try:
            instance = AuctionProduct.objects.get(pk=pk)
            # Mark deletion requested
            # instance.is_approved = False
            instance.delete_requested = True
            instance.save()
            vendor = instance.vendor
            seller = vendor.user
            User = get_user_model()
            admin_emails = list(User.objects.filter(is_superuser=True, is_active=True).values_list('email', flat=True))
            print("admin_emails", admin_emails)
            full_name = f"{seller.first_name} {seller.last_name}".strip()
            # Send email to admin
            send_mail(
                subject='[Deletion Request] Auction Product Deletion Requested by Seller',
                message=f'''Dear Admin,
                        A seller has requested deletion of an auction product.
                        Product ID: {instance.id}
                        Product Name: {instance.name}
                        Submitted By: {full_name}
                        Seller Email: {seller.email}
                        Please log in to the admin panel to review and approve the deletion.
                        Regards,
                        {full_name}''',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=admin_emails,  # You should define ADMIN_EMAIL in settings.py
                fail_silently=False
            )

            return Response(
                {"message": "Deletion requested. Waiting for admin approval."},
                status=status.HTTP_202_ACCEPTED
            )
        except AuctionProduct.DoesNotExist:
            return Response({"error": "Auction product not found"}, status=status.HTTP_404_NOT_FOUND)


  
class RequestDeleteImageView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request, image_id):
        image = ProductImage.objects.get(id=image_id)
        # Determine the owner
        owner, product_name = self._get_image_owner_and_product_name(image)
        if not owner or request.user != owner:
            return Response({"error": "You do not have permission to request deletion of this image."}, status=403)
        # Flag for deletion
        image.delete_requested = True
        image.save()
        full_name = f"{owner.first_name} {owner.last_name}".strip()
        admin_emails = list(User.objects.filter(is_superuser=True).values_list("email", flat=True))
        send_mail(
            subject="Image Deletion Request by Seller",
            message=f'''Dear Admin,
                    A seller has requested to delete an image from their product.
                    Seller: {full_name}
                    Email: {owner.email}
                    Product Name: {product_name}
                    Image ID: {image.id}
                    Please review and delete it via the admin panel.
                    Regards,
                    BestGlobeShop Notification System''',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=admin_emails,
            fail_silently=False
        )
        return Response({"message": "Image deletion request sent to admin."}, status=202)


# ending soon auction product view
class EndingSoonAuctionProductListView(ListAPIView):
    serializer_class = AuctionProductSerializer

    def get_queryset(self):
        now = timezone.now()
        soon = now + timedelta(hours=1)  # Change to your desired "ending soon" window
        return AuctionProduct.objects.filter(is_active=True, end_time__gt=now, end_time__lte=soon).order_by('end_time')


class SellerDeleteRequestView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        user = request.user
        full_name = f"{user.first_name} {user.last_name}".strip()
        vendor = user.vendor_profile
        vendor.pending_deletion = True
        vendor.save()
        # Notify Admins
        send_mail(
            subject="Seller Account Deletion Request",
            message=f'''Dear Admin,
                    A seller has requested account deletion.
                    Name: {full_name}
                    Email: {user.email}
                    Username: {user.username}
                    Please log in to the admin panel to take appropriate action.
                    Regards,
                    {full_name}
                    System Notification
                    ''',
            from_email=settings.DEFAULT_FROM_EMAIL,  # Use your configured SMTP sender
            recipient_list=admin_emails,
            fail_silently=False
        )

        return Response({"message": "Deletion requested. Waiting for admin approval.."}, status=200)

class SellerChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')

        if not old_password or not new_password or not confirm_password:
            return Response({'error': 'Old password, new password, and confirmation are required.'}, status=status.HTTP_400_BAD_REQUEST)

        if not user.check_password(old_password):
            return Response({'error': 'Old password is incorrect.'}, status=status.HTTP_400_BAD_REQUEST)

        if new_password != confirm_password:
            return Response({'error': 'New passwords do not match.'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()

        return Response({'message': 'Password changed successfully.'}, status=status.HTTP_200_OK)

  
# Seller Payout API View
class SellerPayoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        vendor = request.user.vendor_profile
        # Get all order items for this vendor
        order_items = OrderItem.objects.filter(product__vendor=vendor)
        # Available balance: delivered and paid
        available_balance = order_items.filter(
            order__order_status=Order.OrderStatus.DELIVERED,
            order__payment_status=Order.PaymentStatus.SUCCESS
        ).aggregate(total=Sum('final_price'))['total'] or 0
        # Pending amount: not delivered or not paid
        pending_amount = order_items.exclude(
            order__order_status=Order.OrderStatus.DELIVERED,
            order__payment_status=Order.PaymentStatus.SUCCESS
        ).aggregate(total=Sum('final_price'))['total'] or 0
        # Lifetime earnings: all delivered and paid
        lifetime_earnings = order_items.filter(
            order__order_status=Order.OrderStatus.DELIVERED,
            order__payment_status=Order.PaymentStatus.SUCCESS
        ).aggregate(total=Sum('final_price'))['total'] or 0
        # Next payout (example: 7 days after last delivered order)
        last_paid_item = order_items.filter(
            order__order_status=Order.OrderStatus.DELIVERED,
            order__payment_status=Order.PaymentStatus.SUCCESS
        ).order_by('-order__updated_at').first()
        if last_paid_item:
            next_payout_date = last_paid_item.order.updated_at + timedelta(days=7)
            next_payout_amount = available_balance  # You can adjust this logic as needed
        else:
            next_payout_date = timezone.now() + timedelta(days=7)
            next_payout_amount = 0

        # Transaction history (all delivered and paid)
        transaction_items = order_items.filter(
            order__order_status=Order.OrderStatus.DELIVERED,
            order__payment_status=Order.PaymentStatus.SUCCESS
        ).order_by('-order__updated_at')

        transaction_history = []
        for item in transaction_items:
            transaction_history.append({
                'id': item.order.id,
                'amount': str(item.final_price),
                'status': item.order.payment_status,
                'date': item.order.updated_at.strftime('%Y-%m-%d'), # Format date as YYYY-MM-DD
                'orderId': item.order.id,
                'method': 'Online Payment' # Assuming a default method for now
            })

        return Response({
            'availableBalance': str(available_balance),
            'pendingAmount': str(pending_amount),
            'lifetimeEarnings': str(lifetime_earnings),
            'nextPayout': {
                'amount': str(next_payout_amount),
                'expectedDate': next_payout_date.strftime('%Y-%m-%d') # Format date as YYYY-MM-DD
            },
            'transactionHistory': transaction_history
        })

# seller analytics view
class SellerAnalyticsAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        vendor = request.user.vendor_profile
        # Total Revenue: sum of final_price for delivered orders
        total_revenue = (
            OrderItem.objects.filter(
                product__vendor=vendor,
                order__order_status=Order.OrderStatus.DELIVERED
            ).aggregate(total=Sum('final_price'))['total'] or 0
        )
        # Total Orders: count of unique delivered orders
        total_orders = (
            Order.objects.filter(
                items__product__vendor=vendor,
                order_status=Order.OrderStatus.DELIVERED
            ).distinct().count()
        )
        # Average Order Value: total revenue / total orders
        average_order_value = float(total_revenue) / total_orders if total_orders > 0 else 0
        # Active Products: count of products marked as active for this vendor
        active_products = Product.objects.filter(vendor=vendor, is_active=True).count()
        # Revenue Trend for the last 6 months
        today = timezone.now()
        revenue_trend = []
        for i in range(6, -1, -1): # Iterate from 6 months ago to current month
            month_start = (today - timedelta(days=30*i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            month_end = (month_start + timedelta(days=30)).replace(day=1, hour=0, minute=0, second=0, microsecond=0) - timedelta(microseconds=1)

            monthly_revenue = OrderItem.objects.filter(
                product__vendor=vendor,
                order__order_status=Order.OrderStatus.DELIVERED,
                order__created_at__gte=month_start,
                order__created_at__lt=month_end
            ).aggregate(total=Sum('final_price'))['total'] or 0

            revenue_trend.append({
                "month": month_start.strftime("%b"),
                "amount": monthly_revenue
            })

        # Top Products (by sales quantity)
        top_products_qs = (
            OrderItem.objects.filter(product__vendor=vendor)
            .values('product__id', 'product__name')
            .annotate(total_sales=Sum('quantity'), total_revenue=Sum('final_price'))
            .order_by('-total_sales')[:5]
        )
        top_products = [
            {
                "name": item['product__name'],
                "sales": item['total_sales'],
                "revenue": item['total_revenue']
            }
            for item in top_products_qs
        ]

        # Recent Activity (last 5 orders/events)
        recent_activity_qs = (
            OrderItem.objects.filter(product__vendor=vendor)
            .select_related('order', 'product', 'order__user')
            .order_by('-order__created_at')[:5]
        )
        recent_activity = []
        for item in recent_activity_qs:
            activity_message = f"New order #{item.order.id} received"
            # You might want to add more sophisticated logic here to determine activity type and message
            recent_activity.append({
                "type": "order",
                "message": activity_message,
                "time": item.order.created_at.strftime("%Y-%m-%d %H:%M:%S") # You can format this as "X minutes ago" in frontend
            })

        data = {
            "totalRevenue": total_revenue,
            "totalOrders": total_orders,
            "averageOrderValue": average_order_value,
            "activeProducts": active_products,
            "revenueTrend": revenue_trend,
            "topProducts": top_products,
            "recentActivity": recent_activity
        }
        return Response({"status": 200,"message": "Success","data": data},status=200)


# class SellerProductDetailsDashboardAPIView(APIView):
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         vendor = request.user.vendor_profile
#         products = Product.objects.filter(vendor=vendor)

#         product_list = []
#         for product in products:
#             image_url = request.build_absolute_uri(product.image.url) if product.image else None
#             product_list.append({
#                 "id": product.id,
#                 "name": product.name,
#                 "category": product.category.name if product.category else None,
#                 "price": product.price,
#                 "stock": product.stock_quantity,
#                 "status": "active" if getattr(product, "is_active", True) else "inactive",
#                 "sales": OrderItem.objects.filter(product=product).aggregate(total=Sum('quantity'))['total'] or 0,
#                 "image": image_url,
#             })

#         data = {
#             "totalProducts": products.count(),
#             "activeProducts": products.filter(is_active=True).count() if hasattr(Product, "is_active") else products.count(),
#             "lowStock": products.filter(stock_quantity__lte=5).count(),
#             "totalSales": OrderItem.objects.filter(product__vendor=vendor).aggregate(total=Sum('quantity'))['total'] or 0,
#             "products": product_list,
#         }
#         return Response(data)

class ProductImageViewSet(viewsets.ModelViewSet):
    serializer_class = ProductImageSerializer
    permission_classes = [IsVendorOrReadOnly]

    def get_queryset(self):
        # Allow anyone to view product images
        return ProductImage.objects.all()

    def perform_create(self, serializer):
        # Only the vendor who owns the product can add images
        product = serializer.validated_data['product']
        self.check_object_permissions(self.request, product)  # Check custom permission
        serializer.save()

    def perform_update(self, serializer):
        # Only the vendor who owns the product can update images
        product = serializer.validated_data['product']
        self.check_object_permissions(self.request, product)  # Check custom permission
        serializer.save()

    def perform_destroy(self, instance):
        # Only the vendor who owns the product can delete images
        self.check_object_permissions(self.request, instance.product)  # Check custom permission
        instance.delete()


# product end


def get_or_create_cart(user):
    """Retrieve existing cart or create a new one safely."""
    profile = getattr(user, 'profile', None)

    if not profile:
        raise ValueError("User profile not found")

    try:
        # Check if a cart already exists
        user_cart = Cart.objects.get(user=profile)
    except Cart.DoesNotExist:
        # If cart does not exist, create a new one
        user_cart = Cart.objects.create(user=profile)

    return user_cart  # Return the existing or newly created cart

class CartViewSet(viewsets.ModelViewSet):
    queryset = Cart.objects.all()
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user.profile)
    
    


    def perform_create(self, serializer):
        user = self.request.user

        if not hasattr(user, 'profile'):
            raise exceptions.ValidationError({"detail": "User profile is required to create a cart."})

        with transaction.atomic():
            # Ensure only one cart exists per user
            user_cart, created = Cart.objects.get_or_create(user=user.profile)

            # Retrieve the product ID
            product_id = self.request.data.get("product_id")
            if not product_id:
                raise exceptions.ValidationError({"product_id": "This field is required."})

            # Check if the product exists
            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                raise exceptions.ValidationError({"product_id": "Invalid product ID."})

            # Create or get the CartItem associated with the cart and product
            cart_item, item_created = CartItem.objects.get_or_create(cart=user_cart, product=product)

            if not item_created:
                cart_item.quantity += 1
                cart_item.save()

            # No need to call serializer.save() because Cart is managed inside create()
            serializer.instance = user_cart
    # def perform_create(self, serializer):
    #     user = self.request.user

    #     if not hasattr(user, 'profile'):
    #         raise exceptions.ValidationError({"detail": "User profile is required to create a cart."})

    #     with transaction.atomic():
    #         # Ensure the user has only one cart
    #         user_cart, created = Cart.objects.get_or_create(user=user.profile)

    #         # Retrieve the product ID from the request data
    #         product_id = self.request.data.get("product_id")
    #         if not product_id:
    #             raise exceptions.ValidationError({"product_id": "This field is required."})

    #         # Check if the product exists
    #         try:
    #             product = Product.objects.get(id=product_id)
    #         except Product.DoesNotExist:
    #             raise exceptions.ValidationError({"product_id": "Invalid product ID."})

    #         # Create or get the CartItem associated with the cart and product
    #     cart_item, item_created = CartItem.objects.get_or_create(cart=user_cart, product=product)

    #     if not item_created:
    #         cart_item.quantity += 1
    #         cart_item.save()

    #     serializer.save()
    # def perform_create(self, serializer):
    #     user = self.request.user

    #     if not hasattr(user, 'profile'):
    #         raise exceptions.ValidationError({"detail": "User profile is required to create a cart."})  # Changed

    #     with transaction.atomic():
    #         # Get or create the user's cart
    #         user_cart, created = Cart.objects.get_or_create(user=user.profile)

    #         # Retrieve the product ID from the request data
    #         product_id = self.request.data.get("product_id")
    #         if not product_id:
    #             raise exceptions.ValidationError({"product_id": "This field is required."})  # Changed

    #         # Check if the product exists
    #         try:
    #             product = Product.objects.get(id=product_id)
    #         except Product.DoesNotExist:
    #             raise exceptions.ValidationError({"product_id": "Invalid product ID."})  # Changed

    #         # Create or get the CartItem associated with the cart and product
    #         cart_item, item_created = CartItem.objects.get_or_create(cart=user_cart, product=product)

    #         # If the item already exists in the cart, increment its quantity
    #         if not item_created:
    #             cart_item.quantity += 1
    #             cart_item.save()

    #         serializer.save()



    
    # def perform_create(self, serializer):
    #     user = self.request.user

    #     if not hasattr(user, 'profile'):
    #         raise ValueError("User profile is required to create a cart.")

    #     with transaction.atomic():
    #         # Get or create the user's cart
    #         user_cart, created = Cart.objects.get_or_create(user=user.profile)

    #         # Retrieve the product ID from the request data
    #         product_id = self.request.data.get("product_id")
    #         if not product_id:
    #             raise ValueError("Product ID is required.")

    #         # Check if the product exists
    #         try:
    #             product = Product.objects.get(id=product_id)
    #         except Product.DoesNotExist:
    #             raise ValueError("Invalid product ID.")

    #         # Create or get the CartItem associated with the cart and product
    #         cart_item, item_created = CartItem.objects.get_or_create(cart=user_cart, product=product)

    #         # If the item already exists in the cart, increment its quantity
    #         if not item_created:
    #             cart_item.quantity += 1
    #             cart_item.save()

    #         # Save only the validated data (avoid passing cart directly)
    #         serializer.save()



    # def perform_create(self, serializer):
    # # Get or create a cart for the user (ensure it doesn't create a duplicate cart)
    #     user_cart, created = Cart.objects.get_or_create(user=self.request.user.profile)
    
    # # Check if product already exists in the cart
    #     product_id = self.request.data.get("product")
    
    # # Get or create the CartItem object
    #     cart_item, item_created = CartItem.objects.get_or_create(cart=user_cart, product_id=product_id)

    #     if not item_created:
    #     # If the item already exists in the cart, increase the quantity
    #         cart_item.quantity += 1
    #         cart_item.save()
    
    # # Perform the save operation to ensure the CartItem is added to the Cart
    #     serializer.save(user=self.request.user.profile)
    
    # def perform_update(self, serializer):
    #     if serializer.instance.user != self.request.user.profile:
    #         raise PermissionDenied("You can only update your own cart.")
    #     serializer.save()

    def perform_update(self, serializer):
        cart = serializer.instance

        if cart.user != self.request.user.profile:
            raise PermissionDenied("You can only update your own cart.")

        items_data = self.request.data.get("items", [])

        # Replace cart items with new data
        cart.items.all().delete()  # remove existing items

        for item_data in items_data:
            product_id = item_data.get("product")  # or "id" if you send CartItem ID
            quantity = item_data.get("quantity", 1)

            if not product_id:
                raise ValidationError("Product ID is required for each cart item.")

            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                raise ValidationError(f"Product with ID {product_id} does not exist.")

            CartItem.objects.create(cart=cart, product=product, quantity=quantity)

        serializer.save()


    def perform_destroy(self, instance):
        if instance.user != self.request.user.profile:
            raise PermissionDenied("You can only delete your own cart.")
        instance.delete()



class CartItemViewSet(viewsets.ModelViewSet):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user_cart = Cart.objects.filter(user=self.request.user.profile).first()
        if not user_cart:
            return CartItem.objects.none()
        return CartItem.objects.filter(cart=user_cart)

    def perform_create(self, serializer):
        user_cart, created = Cart.objects.get_or_create(
            user=self.request.user.profile,
            defaults={'user': self.request.user.profile}
        )
        product_id = self.request.data.get('product')
        product = Product.objects.filter(id=product_id).first()
        if not product:
            raise exceptions.ValidationError({"product": "Invalid product ID."}) 
        serializer.save(cart=user_cart, product=product)

    def perform_update(self, serializer):
        if serializer.instance.cart.user != self.request.user.profile:
            raise PermissionDenied("You can only update items in your own cart.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.cart.user != self.request.user.profile:
            raise PermissionDenied("You can only delete items from your own cart.")
        instance.delete()

# check pincode Serviceavalability
class PincodeServiceabilityAPIView(APIView):
    permission_classes = [AllowAny]
    def get(self, request, *args, **kwargs):
        pincode = request.query_params.get('pincode')
        if not pincode:
            return Response({"error": "Pincode is required."}, status=status.HTTP_400_BAD_REQUEST)
        DELHIVERY_TOKEN = getattr(settings, "DELHIVERY_API_KEY", None)
        url = f"https://track.delhivery.com/api/pin-codes/json/?token={DELHIVERY_TOKEN}&filter_codes={pincode}"
        try:
            response = requests.get(url)
            data = response.json()  
            is_serviceable = False
            for entry in data.get("delivery_codes", []):
                if str(entry.get("pin_code")) == str(pincode):
                    is_serviceable = True
                    break
            return Response({
                "serviceable": is_serviceable,
                "matched_pincodes": pincode
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
import hmac
import hashlib

def generate_mock_signature(order_id, payment_id, secret):
    message = f"{order_id}|{payment_id}"
    signature = hmac.new(
        bytes(secret, 'utf-8'),
        msg=bytes(message, 'utf-8'),
        digestmod=hashlib.sha256
    ).hexdigest()
    return signature
            
class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    # def get_queryset(self):
    #     return Order.objects.filter(user=self.request.user.profile)
    def get_queryset(self):
        if not hasattr(self.request.user, 'profile'):
            raise PermissionDenied("User profile not found.")
        return Order.objects.filter(user=self.request.user.profile)

    def perform_create(self, serializer):
        address = serializer.validated_data.get('address')
        user_profile = self.request.user.profile
        if not address:
            raise exceptions.ValidationError({"address": "This field is required."})
        existing_order = Order.objects.filter(
            user=user_profile,
            address=address,
            order_status=Order.OrderStatus.PENDING,
            payment_status=Order.PaymentStatus.PENDING
        ).first()
        if existing_order:
            raise exceptions.ValidationError({"detail": "You already have a pending order with this address."})    
        # print(address, 'address')
        order_instance = serializer.save(
            user=user_profile,
            address=address,
            order_status=Order.OrderStatus.PENDING,
            payment_status=Order.PaymentStatus.PENDING
        )
        CustomersOrderTrackingEvent.objects.create(
        order=order_instance ,
        status=Order.OrderStatus.PENDING,
    )
        

    def perform_update(self, serializer):
        if serializer.instance.user != self.request.user.profile:
            raise PermissionDenied("You can only update your own orders.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.user != self.request.user.profile:
            raise PermissionDenied("You can only delete your own orders.")
        instance.delete()


    @action(detail=True, methods=['post'])
    def create_razorpay_order(self, request, pk=None):
        order = self.get_object()
        
        # Validate order state
        if order.payment_method != Order.PaymentMethod.RAZORPAY:
            return Response(
                {"error": "Invalid payment method"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if order.payment_status != Order.PaymentStatus.PENDING:
            return Response(
                {"error": "Order payment already processed"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Initialize Razorpay client
            client = razorpay.Client(
                auth=('rzp_test_RDXDGN2SMsou2S', 'J7J8seU1ASapEh1I4Bg0TkrB')
            )
            
            # Create Razorpay order
            payment_data = {
                'amount': int(order.total_price * 100),  # Amount in paise
                'currency': 'INR',
                'receipt': f'order_{order.id}',
                'notes': {
                    'order_id': str(order.id),
                    'address': str(order.address),
                    'customer_email': order.user.user.email
                }
            }
            
            razorpay_order = client.order.create(data=payment_data)
            
            # Update order with Razorpay details
            order.razorpay_order_id = razorpay_order['id']
            order.save()
            # Mock values for Postman testing
            mock_payment_id = f"pay_mock_{order.id}"
            secret = "J7J8seU1ASapEh1I4Bg0TkrB"  # use your Razorpay secret
            mock_signature = generate_mock_signature(
                razorpay_order['id'], mock_payment_id, secret
            )

            
            
            return Response({
                'order_id': razorpay_order['id'],
                'amount': payment_data['amount'],
                'currency': payment_data['currency'],
                'key': 'rzp_test_RDXDGN2SMsou2S',
                'mock_payment_id':mock_payment_id,
                'mock_signature':mock_signature
                
            })
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['post'])
    def verify_razorpay_payment(self, request, pk=None):
        order = self.get_object()
        
        # Get payment details from request
        payment_id = request.data.get('razorpay_payment_id')
        razorpay_order_id = request.data.get('razorpay_order_id')
        signature = request.data.get('razorpay_signature')

        if not all([payment_id, razorpay_order_id, signature]):
            return Response(
                {"error": "Missing payment details"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            if settings.DEBUG:
                secret = "J7J8seU1ASapEh1I4Bg0TkrB" 
                generated_signature = hmac.new(
                    bytes(secret, 'utf-8'),
                    msg=bytes(f"{razorpay_order_id}|{payment_id}", 'utf-8'),
                    digestmod=hashlib.sha256
                ).hexdigest()

                if generated_signature != signature:
                    order.payment_status = Order.PaymentStatus.FAILED
                    order.order_status = Order.OrderStatus.CANCELED
                    order.notes = "Local signature verification failed"
                    order.save()
                    return Response({"error": "Invalid payment signature"}, status=400)

                # ✅ Mock successful payment
                order.payment_status = Order.PaymentStatus.SUCCESS
                order.order_status = Order.OrderStatus.PROCESSING
                order.transaction_id = payment_id
                order.notes = f"""
                    Mock Payment Successful
                    Payment ID: {payment_id}
                    Order ID: {razorpay_order_id}
                    Amount: {order.total_price}
                    Method: TEST
                """
                # order.tracking_number = "TRK" + str(order.id).zfill(8)  # Example: TRK00000001
                order.save()
                CustomersOrderTrackingEvent.objects.create(
                order=order,
                status=order.order_status,
                
            )

                return Response({
                    "message": "Payment verified successfully (LOCAL TEST MODE)",
                    "order_status": order.order_status,
                    "payment_status": order.payment_status
                })

            # ✅ Production mode: verify with Razorpay servers
            else:
                # Initialize Razorpay client
                client = razorpay.Client(
                    auth=('rzp_test_RDXDGN2SMsou2S', 'J7J8seU1ASapEh1I4Bg0TkrB')
                )

                # Verify signature
                params_dict = {
                    'razorpay_payment_id': payment_id,
                    'razorpay_order_id': razorpay_order_id,
                    'razorpay_signature': signature
                }

                try:
                    client.utility.verify_payment_signature(params_dict)
                except Exception:
                    # Signature verification failed
                    order.payment_status = Order.PaymentStatus.FAILED
                    order.order_status = Order.OrderStatus.CANCELED
                    order.notes = "Payment signature verification failed"
                    order.save()

                    return Response(
                        {"error": "Invalid payment signature"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                # Get payment details from Razorpay
                payment = client.payment.fetch(payment_id)

                # Verify payment amount
                if payment['amount'] != int(order.total_price * 100):
                    order.payment_status = Order.PaymentStatus.FAILED
                    order.order_status = Order.OrderStatus.CANCELED
                    order.notes = "Payment amount mismatch"
                    order.save()
                    return Response(
                        {"error": "Payment amount mismatch"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                # Update order with successful payment
                order.payment_status = Order.PaymentStatus.SUCCESS
                order.order_status = Order.OrderStatus.PROCESSING
                order.transaction_id = payment_id
                order.notes = f"""
                    Payment Successful
                    Payment ID: {payment_id}
                    Order ID: {razorpay_order_id}
                    Amount: {payment['amount'] / 100}
                    Method: {payment.get('method', 'N/A')}
                    """
                order.save()
                 # Create tracking event
                CustomersOrderTrackingEvent.objects.create(
                    order=order,
                    status=order.order_status,
                )

                return Response({
                    "message": "Payment verified successfully",
                    "order_status": order.order_status,
                    "payment_status": order.payment_status
                })

        except Exception as e:
            # Log the error for debugging
            print(f"Payment verification error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            

    @action(detail=True, methods=['post'])
    def process_cod_order(self, request, pk=None):
        order = self.get_object()
        
        if order.payment_method != Order.PaymentMethod.COD:
            return Response(
                {"error": "Invalid payment method"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            order.order_status = Order.OrderStatus.PROCESSING
            order.payment_status = Order.PaymentStatus.PENDING
            order.notes = "Cash on Delivery order confirmed"
            order.save()
            OrderTrackingEvent.objects.create(
            order=order,
            status=order.order_status,
        )
            

            return Response({
                "message": "COD order processed successfully",
                "order_status": order.order_status,
                "payment_status": order.payment_status
            })

        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        


class OrderItemViewSet(viewsets.ModelViewSet):
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return OrderItem.objects.filter(order__user=self.request.user.profile)

    def perform_create(self, serializer):
        order_id = self.request.data.get('order')
        try:
            order = Order.objects.get(id=order_id, user=self.request.user.profile)
            product = Product.objects.get(id=self.request.data.get('product'))
            serializer.save(
                order=order,
                product=product,
                quantity=self.request.data.get('quantity'),
                final_price=self.request.data.get('final_price')
            )
        except Order.DoesNotExist:
            raise ValidationError("The specified order does not belong to the authenticated user.")
        except Product.DoesNotExist:
            raise ValidationError("The specified product does not exist.")




class PolicyViewSet(viewsets.ModelViewSet):
    queryset = Policie.objects.all()
    serializer_class = PolicySerializer
    permission_classes = [AllowAny]


class BlogViewSet(viewsets.ModelViewSet):
    queryset = Blog.objects.all()
    serializer_class = BlogSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'


class HeroSlideViewSet(viewsets.ModelViewSet):
    queryset = HeroSlide.objects.all()
    serializer_class = HeroSlideSerializer
    permission_classes = [AllowAny]




#================================================================================================

class OrderViewSett(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user.profile)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user.profile)

    def perform_update(self, serializer):
        if serializer.instance.user != self.request.user.profile:
            raise PermissionDenied("You can only update your own orders.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.user != self.request.user.profile:
            raise PermissionDenied("You can only delete your own orders.")
        instance.delete()



logger = logging.getLogger(__name__)

class ReelsVideoUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]  # Handle file uploads

    def post(self, request, *args, **kwargs):
        try:
            logger.info(f"Request data: {request.data}")
            logger.info(f"Uploaded files: {request.FILES}")

            # Extract non-file data
            data = request.data.dict()
            data['uploaded_by'] = request.user.id  # Automatically associate the user

            # Validate and save the ReelsVideo instance
            serializer = ReelsVideoSerializer(data=data)
            if serializer.is_valid():
                instance = serializer.save()

                # Assign and save files (video and thumbnail)
                video_file = request.FILES.get('video')
                thumbnail_file = request.FILES.get('thumbnail')

                if video_file:
                    instance.video = video_file
                    logger.info(f"Video file {video_file.name} successfully assigned.")
                if thumbnail_file:
                    instance.thumbnail = thumbnail_file
                    logger.info(f"Thumbnail file {thumbnail_file.name} successfully assigned.")

                instance.save()

                logger.info("Video uploaded successfully!")
                return Response(
                    {
                        "message": "Video uploaded successfully!",
                        "data": serializer.data,
                        "logs": [
                            f"Request data: {request.data}",
                            f"Uploaded files: {request.FILES}",
                        ],
                    },
                    status=status.HTTP_201_CREATED,
                )

            logger.warning(f"Validation errors: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"An error occurred: {str(e)}")
            return Response(
                {
                    "error": "An error occurred while uploading the video.",
                    "details": str(e),
                    "logs": [
                        f"Request data: {request.data}",
                        f"Uploaded files: {request.FILES}",
                    ],
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )



class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Use the ChangePasswordSerializer to validate the incoming data
        serializer = ChangePasswordSerializer(data=request.data)

        if serializer.is_valid():
            current_password = serializer.validated_data['currentPassword']
            new_password = serializer.validated_data['newPassword']

            # Check if the current password is correct
            if not check_password(current_password, request.user.password):
                return Response({'message': 'Current password is incorrect'}, status=400)

            # Change the password
            request.user.set_password(new_password)
            request.user.save()

            return Response({'message': 'Password changed successfully!'}, status=200)

        return Response(serializer.errors, status=400)


# class ChangePasswordView(APIView):
#     permission_classes = [IsAuthenticated]  # Ensure the user is authenticated

#     def post(self, request):
#         # Extract data from the request
#         current_password = request.data.get('currentPassword')
#         new_password = request.data.get('newPassword')
#         confirm_password = request.data.get('confirmPassword')

#         # Validate input
#         if not current_password or not new_password or not confirm_password:
#             return Response({'message': 'All fields are required'}, status=400)

#         if new_password != confirm_password:
#             return Response({'message': 'New password and confirmation do not match'}, status=400)

#         # Check if the current password is correct
#         if not check_password(current_password, request.user.password):
#             return Response({'message': 'Current password is incorrect'}, status=400)

#         # Change the password
#         request.user.set_password(new_password)
#         request.user.save()

#         return Response({'message': 'Password changed successfully!'}, status=200)
    

    # show uploded reels for user

class ReelsVideoList(APIView):
    def get(self, request):
        reels = ReelsVideo.objects.all()
        serializer = ReelsVideoSerializer(reels, many=True)
        return Response(serializer.data)
    



class ProductDetailViewByID(APIView):
    permission_classes = [IsVendorOrReadOnly]

    allowed_types = {
        "old": OldProductSerializer,
        "new": ProductSerializer,
        "medicine": MedicineProductSerializer,
        "grocery": GroceryProductSerializer,
    }

    model_classes = {
        "old": OldProduct,
        "new": Product,
        "medicine": MedicineProduct,
        "grocery": GroceryProduct,
    }

    def get_object(self, product_id, product_type, is_approved=None):
        model_class = self.model_classes.get(product_type)
        if not model_class:
            raise ValidationError({"detail": "Invalid product type"})

        filter_kwargs = {"pk": product_id}
        if is_approved is not None:
            filter_kwargs["is_approved"] = is_approved

        try:
            return model_class.objects.get(**filter_kwargs)
        except model_class.DoesNotExist:
            raise NotFound("Product not found")

    def get(self, request):
        product_type = request.query_params.get("product_type")
        product_id = request.query_params.get("product_id")
        is_approved_param = request.query_params.get("is_approved")

        if not product_type:
            raise ValidationError({"detail": "product_type query parameter is required"})
        if not product_id:
            raise ValidationError({"detail": "product_id query parameter is required"})

        # Convert product_id to int
        try:
            product_id = int(product_id)
        except ValueError:
            raise ValidationError({"detail": "product_id must be an integer"})

        # Parse is_approved value
        if is_approved_param is not None:
            if is_approved_param.lower() in ["true", "1"]:
                is_approved = True
            elif is_approved_param.lower() in ["false", "0"]:
                is_approved = False
            else:
                raise ValidationError({"detail": "Invalid value for is_approved. Use true or false."})
        else:
            is_approved = None

        product = self.get_object(product_id, product_type, is_approved)

        serializer_class = self.allowed_types.get(product_type)
        if not serializer_class:
            raise ValidationError({"detail": "Invalid product type for serializer"})

        serializer = serializer_class(product)
        return Response(serializer.data)



# class ProductViewSet(APIView):
#     # permission_classes = [IsVendorOrReadOnly]
#     # def get(self, request):
#     #     # Allow anyone to view all products
#     #     products = Product.objects.filter(is_approved=True,status="published")
#     #     serializer = ProductSerializer(products, many=True)
#     #     return Response(serializer.data)

#     # permission_classes = [IsVendorOrReadOnly]
#     parser_classes = [MultiPartParser, FormParser]
#     allowed_types = {
#         "old": OldProductSerializer,
#         "new": ProductSerializerSeller,
#         "medicine": MedicineProductSerializer,
#         "grocery": GroceryProductSerializer,
#     }
#     model_classes = {
#         "old": OldProduct,
#         "new": Product,
#         "medicine": MedicineProduct,
#         "grocery": GroceryProduct,
#     }

#     def get_queryset(self):
#         product_type = self.request.query_params.get('product_type')
#         product_id = self.request.query_params.get('id')  # optional

#         model_class = self.model_classes.get(product_type)
#         if not model_class:
#             return Product.objects.none()  # invalid type, return empty

#         queryset = model_class.objects.all()

#         if product_id:
#             # Ensure the ID exists in this product type
#             queryset = queryset.filter(id=product_id)

#         return queryset

#     # get  product data              
#     def get(self, request):
#         product_type = request.query_params.get("product_type")
#         serializer_class = self.allowed_types.get(product_type)
#         queryset = self.get_queryset()
#         model_class = self.model_classes.get(product_type)


#         if not serializer_class or queryset is None:
#             return Response(
#                 {"error": "The specified product type is not supported."},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         is_approved_param = request.query_params.get("is_approved")
#         min_price = request.query_params.get("min_price")
#         max_price = request.query_params.get("max_price")
#         search = request.query_params.get("search")
#         sort_by = request.query_params.get("sort_by")  
        
#         # Apply filters to the queryset
#         queryset = self.get_queryset()

#         if is_approved_param is not None:
#             queryset = queryset.filter(is_approved=is_approved_param.lower() == "true")
#         if min_price:
#             queryset = queryset.filter(price__gte=min_price)
#         if max_price:
#             queryset = queryset.filter(price__lte=max_price)
#         if search:
#             queryset = queryset.filter(Q(name__icontains=search) | Q(price__icontains=search))
#         if sort_by == "low":
#             queryset = queryset.order_by("price")
#         elif sort_by == "high":
#             queryset = queryset.order_by("-price")
#         elif sort_by == "name":
#             queryset = queryset.order_by("name")
#         elif sort_by == "availability":
#             queryset = queryset.order_by("-is_approved")

#         # ✅ Now apply prefetch_related on already filtered queryset
#         queryset = queryset.prefetch_related(
#             'questions__answer',
#             'images', 'size', 'color'
#         )

#         # Serialize
#         serializer = serializer_class(queryset, many=True)
#         return Response(serializer.data, status=status.HTTP_200_OK)


#     def post(self, request):
#         # Only authenticated users (vendors) can create products
#         if not request.user.is_authenticated:
#             return Response({"detail": "Authentication required."}, status=status.HTTP_401_UNAUTHORIZED)
        
#         # Set the vendor to the currently authenticated user's vendor profile
#         vendor_profile = request.user.vendor_profile
#         serializer = ProductSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save(vendor=vendor_profile)
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ProductViewSet(APIView):
  def get(self, request):
    product_type = request.query_params.get("product_type")
    is_approved_param = request.query_params.get("is_approved")
    min_price = request.query_params.get("min_price")
    max_price = request.query_params.get("max_price")
    search = request.query_params.get("search")
    sort_by = request.query_params.get("sort_by")
    

    allowed_types = {
        "old": OldProductSerializer,
        "new": ProductSerializerSeller,
        "medicine": MedicineProductSerializer,
        "grocery": GroceryProductSerializer,
    }
    model_classes = {
        "old": OldProduct,
        "new": Product,
        "medicine": MedicineProduct,
        "grocery": GroceryProduct,
    }

    def apply_filters(queryset):
        if is_approved_param is not None:
            if is_approved_param.lower() in ["true", "1", "yes"]:
                queryset = queryset.filter(is_approved=True)
            elif is_approved_param.lower() in ["false", "0", "no"]:
                queryset = queryset.filter(is_approved=False)

        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(price__icontains=search))

        return queryset


    def apply_sorting(queryset):
        if sort_by == "low":
            return queryset.order_by("price")
        elif sort_by == "high":
            return queryset.order_by("-price")
        elif sort_by == "name":
            return queryset.order_by("name")
        elif sort_by == "availability":
            return queryset.order_by("-is_approved")
        return queryset

    if product_type:
        serializer_class = allowed_types.get(product_type)
        model_class = model_classes.get(product_type)

        if not serializer_class or not model_class:
            return Response(
                {"error": "The specified product type is not supported."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ✅ Explicitly filter by product_type
        queryset = model_class.objects.filter(product_type=product_type)

        queryset = apply_filters(queryset)
        queryset = apply_sorting(queryset)
        queryset = queryset.prefetch_related('questions__answer', 'images', 'size', 'color')

        serializer = serializer_class(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


    else:
        combined_data = []

        for key in model_classes:
            model_class = model_classes[key]
            serializer_class = allowed_types[key]

            queryset = model_class.objects.all()
            queryset = apply_filters(queryset)
            queryset = apply_sorting(queryset)
            queryset = queryset.prefetch_related('questions__answer', 'images', 'size', 'color')

            serializer = serializer_class(queryset, many=True)
            combined_data.extend(serializer.data)

        return Response(combined_data, status=status.HTTP_200_OK)



    

# class ProductDetailView(APIView):
#     permission_classes = [IsVendorOrReadOnly]
#     def get_object(self, pk):
#         try:
#             return Product.objects.get(pk=pk)
#         except Product.DoesNotExist:
#             raise ValidationError("Product not found")

#     def get(self, request, pk):
#         # Allow anyone to view a specific product
#         product = self.get_object(pk)
#         serializer = ProductSerializer(product)
#         return Response(serializer.data)

#     def put(self, request, pk):
#         # Only the vendor who owns the product can update it
#         product = self.get_object(pk)
#         self.check_object_permissions(request, product)  # Check custom permission
#         serializer = ProductSerializer(product, data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#     def delete(self, request, pk):
#         # Only the vendor who owns the product can delete it
#         product = self.get_object(pk)
#         self.check_object_permissions(request, product)  # Check custom permission
#         product.delete()
#         return Response(status=status.HTTP_204_NO_CONTENT)





class ProductDetailView(APIView):
    # permission_classes = [IsVendorOrReadOnly]

    allowed_types = {
        "old": OldProductSerializer,
        "new": ProductSerializer,
        "medicine": MedicineProductSerializer,
        "grocery": GroceryProductSerializer,
    }

    model_classes = {
        "old": OldProduct,
        "new": Product,
        "medicine": MedicineProduct,
        "grocery": GroceryProduct,
    }

    def get_object(self, pk, product_type, is_approved=None):
        model_class = self.model_classes.get(product_type)
        if not model_class:
            raise ValidationError({"detail": "Invalid product type"})

        filter_kwargs = {"pk": pk}
        if is_approved is not None:
            filter_kwargs["is_approved"] = is_approved

        try:
            return model_class.objects.get(**filter_kwargs)
        except model_class.DoesNotExist:
            raise NotFound("Product not found")

    def get(self, request, pk):
        product_type = request.query_params.get("product_type")
        if not product_type:
            raise ValidationError({"detail": "product_type query parameter is required"})

        # Handle is_approved query param
        is_approved_param = request.query_params.get("is_approved")
        if is_approved_param is not None:
            if is_approved_param.lower() in ["true", "1"]:
                is_approved = True
            elif is_approved_param.lower() in ["false", "0"]:
                is_approved = False
            else:
                raise ValidationError({"detail": "Invalid value for is_approved. Use true or false."})
        else:
            is_approved = None  # Don't filter by is_approved if not provided

        product = self.get_object(pk, product_type, is_approved=is_approved)

        serializer_class = self.allowed_types.get(product_type)
        if not serializer_class:
            raise ValidationError({"detail": "Invalid product type for serializer"})

        serializer = serializer_class(product)
        return Response(serializer.data)


    def put(self, request, pk):
        product_type = request.query_params.get("product_type")
        if not product_type:
            raise ValidationError("product_type query parameter is required")

        product = self.get_object(pk, product_type)
        self.check_object_permissions(request, product)

        serializer_class = self.allowed_types.get(product_type)
        serializer = serializer_class(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        product_type = request.query_params.get("product_type")
        if not product_type:
            raise ValidationError("product_type query parameter is required")

        product = self.get_object(pk, product_type)
        self.check_object_permissions(request, product)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)





#seller delivery api


class CreateShipmentAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        try:
            # Validate shipments
            shipments = request.data.get("shipments", [])
            if not shipments or not isinstance(shipments, list):
                return Response({"error": "shipments list is required"}, status=status.HTTP_400_BAD_REQUEST)

            # Get order_id from first shipment
            order_id = shipments[0].get("order")
            if not order_id:
                return Response({"error": "order_id is required in shipments"}, status=status.HTTP_400_BAD_REQUEST)

            # Fetch order
            try:
                order = Order.objects.get(id=order_id)
            except Order.DoesNotExist:
                return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

            # Get Delhivery API token
            DELHIVERY_TOKEN = getattr(settings, "DELHIVERY_API_KEY", None)
            if not DELHIVERY_TOKEN:
                return Response({"error": "DELHIVERY_API_KEY not configured"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            # Prepare payload: use x-www-form-urlencoded
            pickup_location = request.data.get("pickup_location", {})
            shipment_data = {
                "pickup_location": pickup_location,
                "shipments": shipments
            }
            payload = {
                "format": "json",
                "data": json.dumps(shipment_data)
            }

            url = "https://track.delhivery.com/api/cmu/create.json"
            headers = {
                "Authorization": f"Token {DELHIVERY_TOKEN}",
                "Accept": "application/json"
                # Remove Content-Type to allow requests to set it for form
            }

            # Send POST request (note: use data=payload not json=payload)
            response = requests.post(url, data=payload, headers=headers, timeout=10)
            data = response.json()
            print("Delhivery Response:", data)

            # Check success
            if data.get("success") and data.get("packages"):
                waybill = data["packages"][0].get("waybill")
                if waybill:
                    order.tracking_number = waybill
                    order.save()
                    return Response({
                        "awb": waybill,
                        "status": "Shipment Created Successfully"
                    }, status=status.HTTP_201_CREATED)
                else:
                    return Response({
                        "error": data.get("rmk", "Waybill not returned by Delhivery"),
                        "remarks": data.get("packages", [{}])[0].get("remarks", [])
                    }, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({
                    "error": data.get("rmk", "Delhivery did not return packages"),
                    "remarks": data.get("packages", [{}])[0].get("remarks", [])
                }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



#seller delivery tracking
class SellerTrackingAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        awb = request.query_params.get("awb")
        if not awb:
            return Response({"error": "AWB number is required"}, status=status.HTTP_400_BAD_REQUEST)

        DELHIVERY_TOKEN = getattr(settings, "DELHIVERY_API_KEY", None)
        url = f"https://track.delhivery.com/api/v1/packages/json/?waybill={awb}&token={DELHIVERY_TOKEN}"

        try:
            response = requests.get(url)
            data = response.json()
            shipment_data = data.get("ShipmentData", [])

            if not shipment_data:
                return Response({"error": "No tracking data found"}, status=status.HTTP_404_NOT_FOUND)

            tracking_info = shipment_data[0].get("Shipment", {})
            checkpoints = tracking_info.get("Scans", [])

            return Response({
                "awb": awb,
                "status": tracking_info.get("Status"),
                "current_location": tracking_info.get("CurrentCity"),
                "destination": tracking_info.get("Destination"),
                "checkpoints": checkpoints
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
#Seller wants to cancel before pickup.
class CancelShipmentAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        awb = request.data.get("awb")
        if not awb:
            return Response({"error": "AWB number is required"}, status=status.HTTP_400_BAD_REQUEST)

        DELHIVERY_TOKEN = getattr(settings, "DELHIVERY_API_KEY", None)
        url = f"https://track.delhivery.com/api/p/edit"
        headers = {"Authorization": f"Token {DELHIVERY_TOKEN}"}
        payload = {"waybill": awb, "cancellation": True}

        try:
            response = requests.post(url, data=payload, headers=headers)
            data = response.json()

            return Response({"awb": awb, "status": "Shipment Cancelled", "response": data}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


#If seller wants Delhivery to pick up from their warehouse.

class PickupRequestAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        payload = {
            "pickup_location": {
                "name": request.data.get("name"),
                "add": request.data.get("address"),
                "city": request.data.get("city"),
                "pin": request.data.get("pincode"),
                "phone": request.data.get("phone"),
                "country": "India"
            },
            "expected_package_count": request.data.get("package_count", 1),
            "pickup_time": request.data.get("pickup_time")  # Optional
        }

        DELHIVERY_TOKEN = getattr(settings, "DELHIVERY_API_KEY", None)
        url = "https://track.delhivery.com/fm/request/new/"
        
        headers = {
            "Authorization": f"Token {DELHIVERY_TOKEN}",
            "Content-Type": "application/json"
        }

        try:
            response = requests.post(url, json=payload, headers=headers)

            try:
                data = response.json()
            except ValueError:
                data = {"raw_response": response.text}  # 👈 fallback if response is not JSON

            if response.status_code in [200, 201]:
                return Response({"pickup_status": "Scheduled", "response": data}, status=status.HTTP_201_CREATED)
            else:
                return Response(
                    {"error": "Delhivery rejected request", "status": response.status_code, "response": data},
                    status=response.status_code,
                )

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# seller can save product as draft 


class ProductDraftCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        vendor_profile = request.user.vendor_profile
        data = request.data
        product_type = data.get("product_type")

        model_classes = {
            "new": Product,
            "old": OldProduct,
            "medicine": MedicineProduct,
            "grocery": GroceryProduct,
        }

        model_class = model_classes.get(product_type)
        if not model_class:
            return Response(
                {"error": "Invalid product type. Allowed: new, old, medicine, grocery."},
                status=status.HTTP_400_BAD_REQUEST
            )

        extra_fields = {}
        if product_type == "medicine":
            extra_fields["expiry_date"] = data.get("expiry_date") or (date.today() + timedelta(days=365))
            extra_fields["batch_number"] = data.get("batch_number") or "DRAFT-BATCH"

        if product_type == "old":
            extra_fields["condition"] = data.get("condition") or "Not specified"

        if product_type == "grocery":
            extra_fields["weight"] = data.get("weight") or "0 kg"

        product = model_class.objects.create(
            vendor=vendor_profile,
            product_type=product_type,
            category_id=data.get("category"),
            subcategory_id=data.get("subcategory"),
            brand_id=data.get("brand"),
            dimension_id=data.get("dimension"),
            name=data.get("name"),
            description=data.get("description"),
            price=data.get("price"),
            stock_quantity=data.get("stock_quantity") or 0,
            status="draft",
            is_approved=False,
            **extra_fields  # ✅ apply defaults for required fields
        )

        return Response({"message": "Draft created", "id": product.id}, status=status.HTTP_201_CREATED)


class ProductPublishAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        vendor_profile = request.user.vendor_profile
        try:
            product = Product.objects.get(id=pk, vendor=vendor_profile, status="draft")
        except Product.DoesNotExist:
            return Response({"error": "Draft not found"}, status=404)

        product.status = "published"
        product.is_approved = False  # wait for admin approval
        product.save()

        return Response({"message": "Product published successfully"}, status=200)

from django.utils.timezone import now

class AuctionDraftCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        vendor_profile = request.user.vendor_profile
        data = request.data

        serializer = AuctionProductCreatePendingSerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated_data = serializer.validated_data

        start_time = validated_data.get("start_time") or now() + timedelta(days=1)
        end_time = validated_data.get("end_time") or start_time + timedelta(days=7)

        # Retrieve the Category instance
        category_id = validated_data["category"]
        try:
            category_instance = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            return Response(
                {"category": ["Invalid category ID."]},
                status=status.HTTP_400_BAD_REQUEST
            )

        auction = AuctionProduct.objects.create(
            vendor=vendor_profile,
            product_type="auction",
            category=category_instance,  # Assign the Category instance here
            subcategory_id=validated_data.get("subcategory_id"),
            brand_id=validated_data.get("brand_id"),
            name=validated_data["name"],
            description=validated_data["description"],
            starting_bid=validated_data["starting_bid"],
            current_bid=validated_data["starting_bid"],
            current_winner=None,
            start_time=start_time,
            end_time=end_time,
            status="draft",
            is_approved=False,
            is_active=True,
        )

        read_serializer = AuctionProductSerializer(auction)
        return Response(read_serializer.data, status=status.HTTP_201_CREATED)


class AuctionDraftListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        vendor_profile = request.user.vendor_profile

        # Get optional query params
        is_approved_param = request.query_params.get('is_approved')
        is_active_param = request.query_params.get('is_active')

        # Base queryset
        drafts = AuctionProduct.objects.filter(
            vendor=vendor_profile,
            status="draft"
        )

        if is_approved_param is not None:
            is_approved = is_approved_param.lower() == 'true'
            drafts = drafts.filter(is_approved=is_approved)

        if is_active_param is not None:
            is_active = is_active_param.lower() == 'true'
            drafts = drafts.filter(is_active=is_active)

        serializer = AuctionProductSerializer(drafts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class AuctionDraftDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk, vendor_profile):
        return get_object_or_404(AuctionProduct, pk=pk, vendor=vendor_profile, status="draft")

    def get(self, request, pk):
        auction = self.get_object(pk, request.user.vendor_profile)
        serializer = AuctionProductSerializer(auction)
        return Response(serializer.data)

    def put(self, request, pk):
        auction = self.get_object(pk, request.user.vendor_profile)
        serializer = AuctionProductSerializer(auction, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        auction = self.get_object(pk, request.user.vendor_profile)
        serializer = AuctionProductSerializer(auction, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        auction = self.get_object(pk, request.user.vendor_profile)
        auction.delete()
        return Response({"message": "Draft deleted."}, status=status.HTTP_204_NO_CONTENT)

class ProductDraftUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, pk):
        vendor_profile = request.user.vendor_profile
        try:
            product = Product.objects.get(id=pk, vendor=vendor_profile, status="draft")
        except Product.DoesNotExist:
            return Response({"error": "Draft not found"}, status=404)

        data = request.data
        product.name = data.get("name", product.name)
        product.description = data.get("description", product.description)
        product.price = data.get("price", product.price)
        product.stock_quantity = data.get("stock_quantity", product.stock_quantity)
        product.category_id = data.get("category", product.category_id)
        product.subcategory_id = data.get("subcategory", product.subcategory_id)
        product.brand_id = data.get("brand", product.brand_id)
        product.dimension_id = data.get("dimension", product.dimension_id)
        product.save()

        if "size" in data:
            product.size.set(data["size"])
        if "color" in data:
            product.color.set(data["color"])

        return Response({"message": "Draft updated successfully"}, status=200)


class ProductDraftListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    model_classes = {
        "old": OldProduct,
        "new": Product,
        "medicine": MedicineProduct,
        "grocery": GroceryProduct,
        
    }

    serializer_classes = {
        "old": OldProductSerializer,
        "new": ProductSerializerSeller,
        "medicine": MedicineProductSerializer,
        "grocery": GroceryProductSerializer,
    }

    def get_queryset(self, request):
        product_type = request.query_params.get("product_type")
        model_class = self.model_classes.get(product_type)
        if not model_class:
            return None

        vendor_profile = request.user.vendor_profile

        # Base queryset filtered by vendor and draft status
        queryset = model_class.objects.filter(
            vendor=vendor_profile,
            status="draft"
        )

        # Optional filters from query params
        is_approved_param = request.query_params.get("is_approved")
        if is_approved_param is not None:
            queryset = queryset.filter(is_approved=is_approved_param.lower() == "true")

        is_active_param = request.query_params.get("is_active")
        if is_active_param is not None:
            queryset = queryset.filter(is_active=is_active_param.lower() == "true")

        # You can add more filters like price range, search, etc. here if needed

        return queryset

    def get(self, request):
        product_type = request.query_params.get("product_type")
        serializer_class = self.serializer_classes.get(product_type)
        queryset = self.get_queryset(request)

        if serializer_class is None or queryset is None:
            return Response(
                {"error": "Invalid or missing product_type."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = serializer_class(queryset, many=True)
        product_data = serializer.data

        # Attach images for each product instance
        for index, obj in enumerate(queryset):
            images = []
            if product_type == "old":
                images = ProductImage.objects.filter(old_product=obj)
            elif product_type == "medicine":
                images = ProductImage.objects.filter(medicine_product=obj)
            elif product_type == "grocery":
                images = ProductImage.objects.filter(grocery_product=obj)
            elif product_type == "new":
                # For new product, check subclass relations dynamically
                if hasattr(obj, 'oldproduct'):
                    images = ProductImage.objects.filter(old_product=obj.oldproduct)
                elif hasattr(obj, 'medicineproduct'):
                    images = ProductImage.objects.filter(medicine_product=obj.medicineproduct)
                elif hasattr(obj, 'groceryproduct'):
                    images = ProductImage.objects.filter(grocery_product=obj.groceryproduct)
                else:
                    images = ProductImage.objects.filter(product=obj)
            else:
                # Fallback empty list if product_type is unknown
                images = []

            product_data[index]["images"] = [img.image.url for img in images if img.image]

        return Response(product_data, status=status.HTTP_200_OK)

class ProductDraftDeleteAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        try:
            vendor_profile = request.user.vendor_profile
            product = Product.objects.get(pk=pk, vendor=vendor_profile, status="draft")
            product.delete()
            return Response({"message": "Draft product deleted successfully."}, status=200)
        except Product.DoesNotExist:
            return Response({"error": "Draft product not found."}, status=404)



class OrderListAPIView(generics.ListAPIView):
    serializer_class = SellerOrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if hasattr(user, "vendor_profile"):
            vendor_profile = user.vendor_profile

            return (
                Order.objects
                .annotate(
                    total_items=Count("items", distinct=True),
                    vendor_items=Count(
                        "items",
                        filter=Q(items__product__vendor=vendor_profile),
                        distinct=True
                    ),
                )
                .filter(total_items=F("vendor_items"))       
                .filter(vendor_items__gt=0)                   #  exclude orders with 0 vendor items
                .prefetch_related("items__product__vendor")
            )

        return Order.objects.filter(user=user.userprofile)


    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(
            queryset,
            many=True,
            context={"request": request}
        )
        return Response(serializer.data)



class OrderDetailAPIView(generics.RetrieveAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "id"

class OrderStatusUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, id):
        try:
            order = Order.objects.get(id=id)
        except Order.DoesNotExist:
            return Response({"error": "Order not found"}, status=404)

        status_value = request.data.get("status")
        if not status_value:
            return Response({"error": "Status is required"}, status=400)

        order.order_status = status_value
        order.save()
        return Response({"message": "Order status updated", "status": order.order_status}, status=200)


# Download Orders Data (CSV)
class OrderDownloadAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = Order.objects.all()
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="orders_{timezone.now().date()}.csv"'

        writer = csv.writer(response)
        writer.writerow(["Order ID", "User", "Status", "Total Price", "Created At"])

        for order in orders:
            writer.writerow([order.id, order.user.user.username, order.order_status, order.total_price, order.created_at])

        return response


# Download Shipping Labels (dummy PDF response)

from reportlab.lib.pagesizes import letter

class OrderLabelsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        order_ids = request.query_params.get("order_ids", "")
        print("=order_ids==",order_ids)
        if not order_ids:
            return Response({"error": "Order IDs required"}, status=400)

        try:
            order_ids = [int(id.strip()) for id in order_ids.split(",")]
        except ValueError:
            return Response({"error": "Invalid order ID format"}, status=400)

        orders = Order.objects.filter(id__in=order_ids)
        
        if not orders.exists():
            return Response({"error": "No orders found"}, status=404)

        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        y = height - 100  # Start from top with margin

        for order in orders:
            print("inside loop")
            try:
                profile = order.user  
                print("==profile=",profile)
                user = profile.user   
                print("==profile=",user)

                username = user.username
                phone = profile.phone_number or "N/A"
            except Exception:
                username = "Guest"
                phone = "N/A"

            # Try to fetch address safely
            user_addresses = Address.objects.filter(user=user)
            if user_addresses.exists():
                addr = user_addresses.first()
                address_parts = [
                    addr.address_line1 or "",
                    addr.city or "",
                    addr.state or "",
                    addr.country or ""
                ]
                address = ", ".join([part for part in address_parts if part]).strip()
            else:
                address = "N/A"

            # Draw on PDF
            p.setFont("Helvetica-Bold", 12)
            p.drawString(50, y, f"Order ID: {order.id}")
            
            p.setFont("Helvetica", 10)
            p.drawString(50, y - 20, f"Customer: {username}")
            p.drawString(50, y - 40, f"Address: {address}")
            p.drawString(50, y - 60, f"Phone: {phone}")
            p.drawString(50, y - 80, f"Status: {order.order_status}")
            
            if hasattr(order, 'created_at'):
                p.drawString(50, y - 100, f"Date: {order.created_at.strftime('%Y-%m-%d %H:%M')}")
                y_offset = 120
            else:
                y_offset = 100

            p.line(50, y - y_offset - 10, width - 50, y - y_offset - 10)
            y -= (y_offset + 40)

            if y < 100:
                p.showPage()
                y = height - 100


        p.save()
        buffer.seek(0)

        response = HttpResponse(buffer, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="order_labels_{len(orders)}.pdf"'
        return response

class ReturnListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return_type = request.query_params.get("type")
        status_filter = request.query_params.get("status")

        queryset = ReturnOrder.objects.all()
        if return_type:
            queryset = queryset.filter(return_type=return_type)
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        serializer = ReturnOrderSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ReturnCreateSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            return_order = serializer.save()
            return Response(ReturnOrderSerializer(return_order).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class ReturnDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            return_order = ReturnOrder.objects.get(pk=pk)
        except ReturnOrder.DoesNotExist:
            return Response({"error": "Return not found"}, status=404)

        serializer = ReturnOrderSerializer(return_order)
        return Response(serializer.data)


class ReturnTrackingAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return_id = request.query_params.get("return_id")
        if not return_id:
            return Response({"error": "return_id required"}, status=400)

        try:
            return_order = ReturnOrder.objects.get(pk=return_id)
        except ReturnOrder.DoesNotExist:
            return Response({"error": "Return not found"}, status=404)

        serializer = ReturnOrderSerializer(return_order)
        return Response(serializer.data)


class CourierPartnerListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        partners = CourierPartner.objects.all()
        serializer = CourierPartnerSerializer(partners, many=True)
        return Response({"partners": serializer.data})


class CourierPartnerSelectAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return_id = request.data.get("return_id")
        courier_id = request.data.get("courier_partner")

        try:
            return_order = ReturnOrder.objects.get(id=return_id)
        except ReturnOrder.DoesNotExist:
            return Response({"error": "Return order not found"}, status=404)

        # assign courier
        return_order.courier_partner_id = courier_id  

        # pretend external courier API gave us tracking_id
        return_order.tracking_id = f"CR-{uuid.uuid4().hex[:8].upper()}"
        return_order.save()

        return Response(ReturnOrderSerializer(return_order).data)
    
# pricing api 
#Summary of pricing performance.
class PricingOverviewAPIView(APIView):
    permission_classes = [IsAuthenticated,IsVendor]

    def get(self, request):
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found."}, status=403)

        data = Product.objects.filter(vendor=vendor_profile).aggregate(
            avg_price=Avg("price"),
            min_price=Min("price"),
            max_price=Max("price"),
            total_products=Count("id")
        )
        return Response(data)

#List all products with pricing.
class PricingProductListAPIView(APIView):
    permission_classes = [IsAuthenticated,IsVendor]

    def get(self, request):
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found."}, status=403)

        products = Product.objects.filter(vendor=vendor_profile)
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)
    
class UpdateProductPriceAPIView(APIView):
    permission_classes = [IsAuthenticated,IsVendor]

    def put(self, request, pk):
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found."}, status=403)

        try:
            product = Product.objects.get(pk=pk, vendor=vendor_profile)
        except Product.DoesNotExist:
            return Response({"error": "Product not found or not owned by you."}, status=404)

        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

#Bulk update product prices.   

class BulkPriceUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated,IsVendor]

    def post(self, request):
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found."}, status=403)

        updates = request.data.get("updates", [])
        updated_products = []

        for item in updates:
            try:
                product = Product.objects.get(id=item["id"], vendor=vendor_profile)
                product.price = item["price"]
                product.save()
                updated_products.append({
                    "id": product.id,
                    "name": product.name,
                    "new_price": product.price
                })
            except Product.DoesNotExist:
                continue  # Skip products not owned by the vendor

        return Response({
            "message": "Prices updated successfully",
            "updated_products": updated_products
        }, status=200)


#claim apis
class ClaimListAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated,IsVendor]

    def get(self, request):
        user = request.user

        # Check if user is a vendor
        if hasattr(user, 'vendor_profile'):
            claims = Claim.objects.filter(product__vendor__user=user)
        else:
            claims = Claim.objects.filter(user=user)

        serializer = ClaimSerializer(claims, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

#  File new claim
class ClaimCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        vendor_profile = getattr(request.user, "vendor_profile", None)
        product_id = request.data.get("product_id")
        order_id = request.data.get("order_id")

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response({"error": "Product not found."}, status=404)

        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return Response({"error": "Order not found."}, status=404)

        if vendor_profile and product.vendor != vendor_profile:
            return Response({"error": "You can only file claims for your own products."}, status=403)

        if not OrderItem.objects.filter(order=order, product=product).exists():
            return Response({"error": "This product is not part of the specified order."}, status=400)

        # Create claim
        data = request.data.copy()
        data["user"] = request.user.id
        serializer = ClaimSerializer(data=data)
        if serializer.is_valid():
            claim = serializer.save()

            response_data = serializer.data

            return Response(
                {
                    "message": "Claim raised successfully",
                    "data": response_data,
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

   
#  Claim details
class ClaimDetailAPIView(APIView):
    permission_classes = [IsAuthenticated,IsVendor]

    def get(self, request, pk):
        user = request.user

        try:
            if hasattr(user, 'vendor_profile'):
                # Vendor: claim must be on their product
                claim = Claim.objects.get(pk=pk, product__vendor__user=user)
            else:
                # Customer: claim must be created by them
                claim = Claim.objects.get(pk=pk, user=user)

        except Claim.DoesNotExist:
            return Response({"error": "Claim not found or access denied."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ClaimSerializer(claim)
        return Response(serializer.data)

# raise - Enhanced claim filing
class RaiseClaimAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """
        - Only raise claim if order is delivered
        - Check if claim already exists
        """
        order_id = request.data.get("order")
        product_id = request.data.get("product")

        # Example: avoid duplicate claim
        if Claim.objects.filter(order_id=order_id, product_id=product_id, user=request.user).exists():
            return Response({"error": "Claim already raised for this product"}, status=400)

        data = request.data.copy()
        data["user"] = request.user.id
        serializer = ClaimSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Claim raised successfully", "data": serializer.data}, status=201)
        return Response(serializer.errors, status=400)

# recent-features - Info API
class ClaimFeaturesAPIView(APIView):
    def get(self, request):
        return Response({
            "features": [
                "Raise claim for refund, replacement, missing items",
                "Track claim status in real-time",
                "Get claim history per order"
            ]
        })


# ✅ GET /inventory - List inventory items
class InventoryListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsVendor]
    serializer_class = InventorySerializer

    def get_queryset(self):
        vendor = self.request.user.vendor_profile
        return Product.objects.filter(vendor=vendor)


# ✅ PUT /inventory/{id} - Update inventory quantity
class InventoryUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsVendor]

    def put(self, request, pk):
        vendor = request.user.vendor_profile
        try:
            product = Product.objects.get(pk=pk, vendor=vendor)  
            # 👆 ensures seller can only update their own product
        except Product.DoesNotExist:
            return Response({"error": "Product not found or not yours"}, status=404)

        stock = request.data.get("stock_quantity")
        if stock is None:
            return Response({"error": "stock_quantity is required"}, status=400)

        product.stock_quantity = stock
        product.save()
        return Response(InventorySerializer(product).data)


# ✅ POST /inventory/bulk-update
class BulkInventoryUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsVendor]

    def post(self, request):
        vendor = request.user.vendor_profile
        products = request.data.get("products", [])

        updated = []
        failed = []

        for item in products:
            try:
                product = Product.objects.get(pk=item["id"], vendor=vendor)

                # ✅ Update allowed fields only
                if "stock_quantity" in item:
                    product.stock_quantity = item["stock_quantity"]
                if "price" in item:
                    product.price = item["price"]
                if "is_active" in item:
                    product.is_active = item["is_active"]
                if "status" in item:
                    product.status = item["status"]

                product.save()
                updated.append(product)

            except Product.DoesNotExist:
                failed.append({
                    "product_id": item.get("id"),
                    "error": "Product not found or not owned by you"
                })

        return Response({
            "updated": InventorySerializer(updated, many=True).data,
            "failed": failed
        })
    
# GET /inventory/catalogs
class InventoryCatalogsView(APIView):
    permission_classes = [IsAuthenticated, IsVendor]

    def get(self, request):
        vendor = request.user.vendor_profile
        categories = Category.objects.prefetch_related(
            Prefetch("products", queryset=Product.objects.filter(vendor=vendor))
        )
        data = {}
        for cat in categories:
            products = cat.products.all()
            if products.exists():
                data[cat.name] = InventorySerializer(products, many=True).data
        return Response(data)


# POST /inventory/bulk-stock-update
class BulkStockUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsVendor]

    def post(self, request):
        vendor = request.user.vendor_profile
        products = request.data.get("products", [])

        updated = []
        failed = []

        for item in products:
            try:
                product = Product.objects.get(pk=item["id"], vendor=vendor)
                if "stock_quantity" in item:
                    product.stock_quantity = item["stock_quantity"]
                    product.save()
                    updated.append(product)
                else:
                    failed.append({
                        "product_id": item.get("id"),
                        "error": "stock_quantity is required"
                    })

            except Product.DoesNotExist:
                failed.append({
                    "product_id": item.get("id"),
                    "error": "Product not found or not owned by you"
                })

        return Response({
            "updated": InventorySerializer(updated, many=True).data,
            "failed": failed
        })


# ✅ GET /inventory/low-stock
class LowStockView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsVendor]
    serializer_class = InventorySerializer

    def get_queryset(self):
        vendor = self.request.user.vendor_profile
        threshold = int(self.request.query_params.get("threshold", 5))
        return Product.objects.filter(vendor=vendor, stock_quantity__lte=threshold)

#barcode api
class BarcodedPackagingOverview(APIView):

    def get(self, request):
        data = {
            "benefits": [
                "Reduce wrong RTOs",
                "Faster claims approval",
                "Improved tracking via barcode scanning"
            ],
            "how_it_works": "Vendors buy barcoded packaging. Each package has a unique QR code that is scanned at delivery.",
        }
        return Response(data)


class BuyBarcodedPackaging(APIView):
    permission_classes = [IsAuthenticated, IsVendor]

    def post(self, request):
        vendor = request.user.vendor_profile
        package_type = request.data.get("package_type", "medium")
        quantity = int(request.data.get("quantity", 1))

        packages = []
        for _ in range(quantity):
            barcode = str(uuid.uuid4())[:12]  # generate short unique barcode
            pkg = BarcodedPackaging.objects.create(
                vendor=vendor,
                package_type=package_type,
                barcode=barcode,
                quantity=1
            )
            packages.append({"barcode": pkg.barcode, "package_type": pkg.package_type})

        return Response({
            "message": f"{quantity} packages purchased successfully",
            "packages": packages
        })

class ScanBarcodedPackaging(APIView):
    permission_classes = [IsAuthenticated, IsVendor]

    def post(self, request):
        barcode = request.data.get("barcode")
        try:
            pkg = BarcodedPackaging.objects.get(barcode=barcode)
            pkg.scanned = True
            pkg.scanned_at = timezone.now()
            pkg.save()
            return Response({"message": "Package scanned successfully", "barcode": barcode})
        except BarcodedPackaging.DoesNotExist:
            return Response({"error": "Invalid barcode"}, status=404)


class BarcodedPackagingStats(APIView):
    permission_classes = [IsAuthenticated, IsVendor]

    def get(self, request):
        vendor = request.user.vendor_profile
        total = BarcodedPackaging.objects.filter(vendor=vendor).count()
        scanned = BarcodedPackaging.objects.filter(vendor=vendor, scanned=True).count()

        stats = {
            "total_purchased": total,
            "total_scanned": scanned,
            "wrong_RTOs_reduced": scanned * 0.8,  # mock logic
            "claims_approved": scanned * 0.9,    # mock logic
        }
        return Response(stats)



class BulkUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        files = request.FILES.getlist("files[]") or request.FILES.getlist("files")
        if not files:
            return Response({"detail": "No files provided"}, status=status.HTTP_400_BAD_REQUEST)

        upload = BulkImageUpload.objects.create(created_by=request.user, total_files=len(files))
        created_items = []

        for f in files:
            item = BulkImageUploadItem.objects.create(
                upload=upload,
                original_file_name=f.name
            )

            # filename prefixed with upload id for traceability
            filename = f"{upload.upload_id}/{uuid.uuid4().hex}_{f.name}"
            try:
                item.stored_file.save(filename, f, save=True)
                item.status = "VALID"
            except Exception as e:
                item.status = "INVALID"
                item.reason = str(e)
            item.save()
            created_items.append(item)

        # Optionally trigger Celery async processing
        if CELERY_AVAILABLE:
            process_bulk_upload_task.delay(str(upload.upload_id))
        else:
            process_bulk_upload_sync(upload.upload_id)

        serializer = BulkImageUploadSerializer(upload, context={"request": request})
        return Response(serializer.data, status=status.HTTP_202_ACCEPTED)


class BulkUploadStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        upload_id = request.query_params.get("upload_id")
        if not upload_id:
            return Response({"detail": "upload_id is required as query parameter"}, status=status.HTTP_400_BAD_REQUEST)

        upload = get_object_or_404(BulkImageUpload, upload_id=upload_id)

        # Only owner or admin can view
        if upload.created_by and upload.created_by != request.user and not request.user.is_staff:
            return Response({"detail": "Not allowed"}, status=status.HTTP_403_FORBIDDEN)

        items = upload.items.all()

        # Dynamically mark VALID if stored_file exists
        for item in items:
            if item.stored_file and item.status != "VALID":
                item.status = "VALID"
                item.reason = None
                item.save()

        items_serialized = BulkImageUploadItemSerializer(items, many=True, context={"request": request}).data

        data = {
            "upload_id": str(upload.upload_id),
            "status": upload.status,
            "total_images": upload.total_files,
            "processed_images": upload.processed_files,
            "valid_images": [i for i in items_serialized if i["status"] == "VALID"],
            "invalid_images": [i for i in items_serialized if i["status"] == "INVALID"],
            "pending_images": [i for i in items_serialized if i["status"] in ("PENDING", "SKIPPED")],
            "result": upload.result,
            "created_at": upload.created_at,
        }
        return Response(data)



class BulkImageUploadListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user

        # ✅ Ensure the user has a VendorProfile
        if not hasattr(user, 'vendor_profile'):
            return Response(
                {'error': 'Only sellers can view their bulk image uploads.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # ✅ Fetch uploads created by the seller
        uploads = BulkImageUpload.objects.filter(created_by=user).order_by('-created_at')
        serializer = BulkImageUploadSerializer(uploads, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class ImageUploadRulesView(APIView):
    permission_classes = []

    def get(self, request, *args, **kwargs):
        rules = {
            "allowed_formats": ["jpg", "jpeg", "png"],
            "max_size_mb": 5,
            "max_resolution": "5000x5000",
            "restrictions": [
                "Watermarks not allowed",
                "Fake branded logos not allowed",
                "Price-tag images not allowed",
                "Pixelated/blurred/unclear images not allowed",
                "Inverted/rotated images not allowed"
            ],
            "client_side_checks": True  # indicate that frontend should pre-validate
        }
        return Response(rules)

class QualityOverviewAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found"}, status=status.HTTP_400_BAD_REQUEST)
        products = Product.objects.filter(is_active=True, vendor=vendor_profile)
        overview = []

        for product in products:
            total_orders = OrderItem.objects.filter(product=product).count()
            bad_ratings = (
                Claim.objects.filter(product=product).count() +
                ReturnOrder.objects.filter(product=product).count()
            )

            if total_orders > 0:
                bad_percentage = (bad_ratings / total_orders) * 100
            else:
                bad_percentage = None

            if bad_percentage is None:
                quality_band = "No score available"
                views = None
            elif bad_percentage <= 15:
                quality_band = "Green"
                views = "1.6X Views"
            elif 15 < bad_percentage <= 22:
                quality_band = "Yellow"
                views = "1X Views"
            elif 22 < bad_percentage <= 25:
                quality_band = "Red"
                views = "0.6X Views"
            else:
                quality_band = "Blocked"
                views = "No Views"

            claims = Claim.objects.filter(product=product).values_list("description", flat=True)[:3]
            returns = ReturnOrder.objects.filter(product=product).values_list("reason", flat=True)[:3]
            feedback = list(claims) + list(returns)

            overview.append({
                "product_id": product.id,
                "name": product.name,
                "total_orders": total_orders,
                "bad_ratings": bad_ratings,
                "bad_percentage": round(bad_percentage, 2) if bad_percentage is not None else None,
                "quality_band": quality_band,
                "views": views,
                "feedback": feedback if feedback else ["No feedback available"],
            })

        return Response({"overview": overview})


class QualityScoreView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found"}, status=status.HTTP_400_BAD_REQUEST)

        user_products = Product.objects.filter(vendor=vendor_profile)
        reviews = ProductReview.objects.filter(product__in=user_products)

        total_ratings = reviews.count()
        bad_ratings = reviews.filter(rating__in=[1, 2]).count()

        if total_ratings > 0:
            bad_percentage = (bad_ratings / total_ratings) * 100
        else:
            bad_percentage = None

        if bad_percentage is None:
            quality_band = "No score available"
            views = None
        elif bad_percentage <= 15:
            quality_band = "Green"
            views = "1.6X Views"
        elif 15 < bad_percentage <= 22:
            quality_band = "Yellow"
            views = "1X Views"
        elif 22 < bad_percentage <= 25:
            quality_band = "Red"
            views = "0.6X Views"
        else:
            quality_band = "Blocked"
            views = "No Views"

        return Response({
            "1_and_2_star_ratings": bad_ratings,
            "total_ratings": total_ratings,
            "quality_score": None if total_ratings == 0 else round(((total_ratings - bad_ratings) / total_ratings) * 100, 2),
            "quality_band": quality_band,
            "views": views
        })


class QualityTopFeedbackView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found"}, status=status.HTTP_400_BAD_REQUEST)

        feedbacks = Claim.objects.filter(
            product__vendor=vendor_profile, status="resolved"
        ).order_by("-created_at")[:10]

        return Response({
            "top_feedback": [
                {"product": fb.product.name, "feedback": fb.description}
                for fb in feedbacks
            ]
        })


class QualityRecommendationsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found"}, status=status.HTTP_400_BAD_REQUEST)

        products = Product.objects.filter(vendor=vendor_profile)
        recommendations = []

        for p in products:
            # Claims: use claim_type + description
            claims = Claim.objects.filter(product=p)
            for claim in claims:
                issue_text = f"Claim: {claim.get_claim_type_display()}"
                if claim.description:
                    issue_text += f" - {claim.description}"

                recommendations.append({
                    "product_id": p.id,
                    "product_name": p.name,
                    "issue": issue_text,
                    "status": claim.status,   # actual claim status
                })

            # Returns: use return_type + reason
            returns = ReturnOrder.objects.filter(product=p)
            for ret in returns:
                issue_text = f"Return: {ret.get_return_type_display()}"
                if ret.reason:
                    issue_text += f" - {ret.reason}"

                recommendations.append({
                    "product_id": p.id,
                    "product_name": p.name,
                    "issue": issue_text,
                    "status": ret.status,   # actual return status
                })

            # Bad reviews (optional: include actual comment)
            bad_reviews = ProductReview.objects.filter(product=p, rating__in=[1, 2])
            for review in bad_reviews:
                issue_text = f"Bad Review (Rating {review.rating})"
                if getattr(review, "comment", None):
                    issue_text += f" - {review.comment}"

                recommendations.append({
                    "product_id": p.id,
                    "product_name": p.name,
                    "issue": issue_text,
                    "status": "pending",   # reviews don’t have workflow status
                })

        return Response({"recommendations": recommendations})



class FixQualityIssueView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        product_id = request.data.get("product_id")
        issue_id = request.data.get("issue_id")
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found"}, status=status.HTTP_400_BAD_REQUEST)

        claim = Claim.objects.filter(
            id=issue_id, product_id=product_id, product__vendor=vendor_profile
        ).first()
        if not claim:
            return Response({"error": "Issue not found or not your product"}, status=status.HTTP_404_NOT_FOUND)

        claim.status = "resolved"
        claim.save()

        return Response({"message": "Issue fixed successfully"})


class BlockedProductsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found"}, status=status.HTTP_400_BAD_REQUEST)

        blocked = Product.objects.filter(deny=True, vendor=vendor_profile)
        data = [{"id": p.id, "name": p.name, "reason": p.reason} for p in blocked]
        return Response({"blocked_products": data})
import time

class SingleCatalogUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        category_id = request.data.get("category")
        subcategory_id = request.data.get("subcategory")
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            return Response({"error": "Invalid category"}, status=status.HTTP_400_BAD_REQUEST)

        subcategory = None
        if subcategory_id:
            try:
                subcategory = SubCategory.objects.get(id=subcategory_id, category=category)
            except SubCategory.DoesNotExist:
                return Response({"error": "Invalid subcategory"}, status=status.HTTP_400_BAD_REQUEST)

        file_id = f"{request.user.id}-{int(time.time())}"
        upload = CatalogUpload.objects.create(
            user=vendor_profile,
            upload_type="single",
            category=category,
            subcategory=subcategory,
            file_id=file_id,
            rows=1,
            qc_status="in_progress",
        )

        serializer = ProductCreateSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            product = serializer.save()
            # upload.qc_status = "pass"
            upload.save()
            return Response({
                "message": "Single catalog uploaded successfully",
                "file_id": file_id,
                "product_id": product.id,
                "qc_status": upload.qc_status,
            }, status=status.HTTP_201_CREATED)

        upload.qc_status = "error"
        upload.save()
        return Response({
            "message": "Product validation failed",
            "file_id": file_id,
            "errors": serializer.errors,
            "qc_status": upload.qc_status,
        }, status=status.HTTP_400_BAD_REQUEST)


from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
import uuid

from api.models import CatalogUpload, VendorProfile

class BulkCatalogUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        file = request.FILES.get("file")
        category_id = request.data.get("category_id")
        subcategory_id = request.data.get("subcategory_id")

        # Ensure file and category_id are provided
        if not file or not category_id:
            return Response({"error": "File and category_id are required"}, status=400)

        # Get vendor profile for the logged-in user
        try:
            vendor_profile = request.user.vendor_profile
        except VendorProfile.DoesNotExist:
            return Response({"error": "Vendor profile not found"}, status=status.HTTP_400_BAD_REQUEST)

        # Debug print
        print("====request.user====", request.user.id)
        print("=vendor_profile.id=", vendor_profile.id)
        print("=vendor_profile.user.id=", vendor_profile.user.id)

        # Safety check: vendor_profile must belong to request.user
        if vendor_profile.user != request.user:
            return Response({"error": "VendorProfile does not match the logged-in user"}, status=400)

        # Save initial upload record with rows=0
        upload = CatalogUpload.objects.create(
            user=vendor_profile,   # ✅ assign VendorProfile instance, not user.id
            upload_type="bulk",
            file=file,
            category_id=category_id,
            subcategory_id=subcategory_id,
            rows=0,
            qc_status="pending",
            file_id=str(uuid.uuid4()),  
        )

        # Trigger async task to process file
        process_bulk_catalog.delay(upload.id)

        return Response({
            "message": "Bulk catalog uploaded successfully. QC in progress.",
            "upload_id": upload.id,
            "qc_status": upload.qc_status
        }, status=201)

#catalog-uploads-status
class CatalogUploadStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        uploads = CatalogUpload.objects.filter(user=request.user.vendor_profile).order_by("-created_at")
        serializer = CatalogUploadSerializer(uploads, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


#catalog-uploads-qc-status
class CatalogUploadQCStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        uploads = CatalogUpload.objects.filter(user=request.user.vendor_profile).order_by("-created_at")

        response_data = []
        for upload in uploads:
            qc_stage = None
            if upload.qc_status == "pending":
                qc_stage = "Action Required"
            elif upload.qc_status == "in_progress":
                qc_stage = "QC In Progress"
            elif upload.qc_status == "error":
                qc_stage = "QC Error"
            elif upload.qc_status == "pass":
                qc_stage = "QC Pass"

            response_data.append({
                "id": upload.id,
                "file_id": upload.file_id,
                "qc_status": upload.qc_status,
                "qc_stage": qc_stage,
                "rows": upload.rows,
                "created_at": upload.created_at,
            })

        return Response(response_data, status=status.HTTP_200_OK)

#warehouse apis
class WarehouseJoinListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Get or create vendor profile for the logged-in user
        vendor, created = VendorProfile.objects.get_or_create(user=request.user)

        serializer = WarehouseJoinSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(supplier=vendor)  # automatically set supplier
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




class WarehouseJoinDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        """Retrieve a single warehouse join application"""
        obj = get_object_or_404(WarehouseJoin, pk=pk)
        serializer = WarehouseJoinSerializer(obj)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        """Update an existing warehouse join application"""
        obj = get_object_or_404(WarehouseJoin, pk=pk)
        serializer = WarehouseJoinSerializer(obj, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        """Partial update"""
        obj = get_object_or_404(WarehouseJoin, pk=pk)
        serializer = WarehouseJoinSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        """Delete a warehouse join application"""
        obj = get_object_or_404(WarehouseJoin, pk=pk)
        obj.delete()
        return Response({"detail": "Deleted successfully"}, status=status.HTTP_204_NO_CONTENT)

class WarehouseRequestCallbackAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Create a warehouse callback request"""
        serializer = WarehouseCallbackRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Callback request submitted successfully", "data": serializer.data},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class WarehouseBenefitsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Return static list of warehouse benefits"""
        benefits = {
            "benefits": [
                {
                    "title": "Grow Sales by 9%-11%",
                    "description": "Benefits from Meesho’s upto Rs 5 customer discount without affecting your margins",
                    "icon": "📈"
                },
                {
                    "title": "100% Protection from RTO & Return Frauds",
                    "description": "Enjoy peace of mind with guaranteed approval on all valid claims",
                    "icon": "🛡️"
                },
                {
                    "title": "Reduce Returns, RTOs & Cancellations by 6-7%",
                    "description": "Reduce damage related returns with our expert handling",
                    "icon": "📉"
                },
                {
                    "title": "Supercharge Operations",
                    "description": "Access real-time inventory tracking and performance insights",
                    "icon": "🚀"
                }
            ]
        }
        return Response(benefits, status=status.HTTP_200_OK)



class WarehouseStatusAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        supplier_id = request.query_params.get("supplier_id")
        if not supplier_id:
            return Response({"error": "supplier_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        join_record = get_object_or_404(WarehouseJoin, supplier_id=supplier_id)

        status_info = {
            "supplier_id": join_record.supplier_id,
            "registration_status": join_record.registration_status,
            "dispatch_status": join_record.dispatch_status,
            "last_updated": join_record.updated_at,
        }
        return Response(status_info, status=status.HTTP_200_OK)

# influencer apis
class InfluencerOverviewView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # create profile if missing
        profile, _ = InfluencerProfile.objects.get_or_create(user=request.user)
        serializer = InfluencerProfileSerializer(profile)
        return Response({"overview": serializer.data}, status=status.HTTP_200_OK)


class InfluencerOptInView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        profile, _ = InfluencerProfile.objects.get_or_create(user=request.user)
        profile.is_opted_in = True
        profile.last_synced = timezone.now()
        profile.save(update_fields=["is_opted_in", "last_synced"])
        return Response({"message": "Opted in to influencer marketing."}, status=status.HTTP_200_OK)


class InfluencerOptOutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        profile, _ = InfluencerProfile.objects.get_or_create(user=request.user)
        profile.is_opted_in = False
        profile.save(update_fields=["is_opted_in"])
        return Response({"message": "Opted out of influencer marketing."}, status=status.HTTP_200_OK)


class InfluencerVisibilityView(APIView):
    """
    Provides additional visibility metrics on Meesho App.
    Example metrics included:
      - reels_uploaded_last_30_days
      - reels_approved_count
      - product_promotions_count (products this influencer has promoted/created)
      - approximate CTR/Conversion derived from order items (very basic)
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile, _ = InfluencerProfile.objects.get_or_create(user=request.user)

        # Time window — last 30 days
        now = timezone.now()
        window_start = now - timedelta(days=30)

        # Basic reels metrics (assumes ReelsVideo.uploaded_by stores auth.User)
        try:
            reels_qs = ReelsVideo.objects.filter(uploaded_by=request.user)
            reels_uploaded_last_30_days = reels_qs.filter(uploaded_at__gte=window_start).count()
            reels_approved = reels_qs.filter(status='approved').count()
        except Exception:
            reels_uploaded_last_30_days = 0
            reels_approved = 0

        # Example product promotions: count of vendor products created by user (if vendor)
        product_promotions_count = 0
        try:
            # Try vendor profile -> products (if exists)
            vendor_profile = getattr(request.user, "vendor_profile", None)
            if vendor_profile:
                product_promotions_count = Product.objects.filter(vendor=vendor_profile, is_active=True).count()
            else:
                # fallback: count products where product name contains username (optional)
                product_promotions_count = Product.objects.filter(name__icontains=request.user.username).count()
        except Exception:
            product_promotions_count = 0

        # Very naive CTR/Conversion (only illustrative)
        # Count total orders that include this user's products in last 30 days and compare with a mock 'views' number
        try:
            # orders_with_influencer_products
            order_items = OrderItem.objects.filter(
                product__vendor=getattr(request.user, "vendor_profile", None),
                created_at__gte=window_start,
            )
            conversions = order_items.count()
        except Exception:
            conversions = 0

        # We'll estimate impressions/views from reels_uploaded * avg_views (dummy)
        estimated_views = reels_approved * 1500 + reels_uploaded_last_30_days * 500  # heuristic

        ctr = None
        conversion_rate = None
        if estimated_views > 0:
            ctr = round((conversions / estimated_views) * 100, 3)
            conversion_rate = round((conversions / max(1, estimated_views)) * 100, 3)

        visibility_data = {
            "reels_uploaded_last_30_days": reels_uploaded_last_30_days,
            "reels_approved": reels_approved,
            "product_promotions_count": product_promotions_count,
            "estimated_views_last_30_days": estimated_views,
            "conversions_last_30_days": conversions,
            "ctr_percent": ctr,
            "conversion_rate_percent": conversion_rate,
        }

        return Response({"visibility": visibility_data}, status=status.HTTP_200_OK)



#Advertisement apis 
class AdsOverview(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        total = Campaign.objects.count()
        active = Campaign.objects.filter(status="active").count()
        paused = Campaign.objects.filter(status="paused").count()
        completed = Campaign.objects.filter(status="completed").count()

        return Response({
            "success": True,
            "data": {
                "total_campaigns": total,
                "active_campaigns": active,
                "paused_campaigns": paused,
                "completed_campaigns": completed,
                "benefits": [
                    "Boost product visibility",
                    "Reach targeted audience",
                    "Pay only for clicks (CPC model)"
                ]
            }
        })
        

class CreateCampaign(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]

    queryset = Campaign.objects.all()
    serializer_class = CampaignCreateSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        campaign = serializer.save()
        return Response({
            "success": True,
            "message": "Campaign created successfully",
            "campaign_id": campaign.id
        }, status=status.HTTP_201_CREATED)


class ListCampaigns(generics.ListAPIView):
    permission_classes = [IsAuthenticated]

    queryset = Campaign.objects.all()
    serializer_class = CampaignSerializer


class CampaignDetail(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, id):
        try:
            campaign = Campaign.objects.get(id=id)
        except Campaign.DoesNotExist:
            return Response({"success": False, "message": "Campaign not found"}, status=404)

        serializer = CampaignSerializer(campaign, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"success": True, "message": "Campaign updated successfully"})

    def delete(self, request, id):
        try:
            campaign = Campaign.objects.get(id=id)
        except Campaign.DoesNotExist:
            return Response({"success": False, "message": "Campaign not found"}, status=404)

        campaign.delete()
        return Response({"success": True, "message": "Campaign deleted successfully"})


#ads-performance
class CampaignPerformance(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        campaign_id = request.query_params.get("campaign_id")
        if not campaign_id:
            return Response({"success": False, "message": "campaign_id required"}, status=400)

        try:
            campaign = Campaign.objects.get(id=campaign_id)
        except Campaign.DoesNotExist:
            return Response({"success": False, "message": "Campaign not found"}, status=404)

        ctr = (campaign.clicks / campaign.impressions * 100) if campaign.impressions > 0 else 0
        cpc = (campaign.total_spent / campaign.clicks) if campaign.clicks > 0 else 0
        roi = (campaign.revenue / campaign.total_spent) if campaign.total_spent > 0 else 0

        return Response({
            "success": True,
            "performance": {
                "campaign_id": campaign.id,
                "impressions": campaign.impressions,
                "clicks": campaign.clicks,
                "ctr": round(ctr, 2),
                "cpc": round(cpc, 2),
                "total_spent": float(campaign.total_spent),
                "orders": campaign.orders,
                "revenue": float(campaign.revenue),
                "roi": round(roi, 2)
            }
        })

#promation management apis
class UpcomingEventsView(generics.ListAPIView):
    queryset = PromotionEvent.objects.filter(status="upcoming")
    serializer_class = PromotionEventSerializer


class LiveEventsView(generics.ListAPIView):
    queryset = PromotionEvent.objects.filter(status="live")
    serializer_class = PromotionEventSerializer


class ExpiredEventsView(generics.ListAPIView):
    queryset = PromotionEvent.objects.filter(status="expired")
    serializer_class = PromotionEventSerializer


class ParticipateEventView(APIView):
    def post(self, request):
        serializer = ParticipationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Successfully participated in event", "data": serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FlexiGrowthOffersView(generics.ListAPIView):
    queryset = FlexiGrowthOffer.objects.all()
    serializer_class = FlexiGrowthOfferSerializer

class DailyDealsView(generics.ListAPIView):
    queryset = DailyDeal.objects.all()
    serializer_class = DailyDealSerializer

class FlashEventsView(generics.ListAPIView):
    queryset = FlashEvent.objects.all()
    serializer_class = FlashEventSerializer



class ExpressInterestView(generics.CreateAPIView):
    serializer_class = InstantCashRequestCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ExpressInterestDeleteView(generics.DestroyAPIView):
    queryset = InstantCashRequest.objects.all()
    serializer_class = InstantCashRequestCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_destroy(self, instance):
        # Optional: Only allow the user who created it to delete
        if instance.user != self.request.user:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can only delete your own requests.")
        instance.delete()



class LoanStatusView(generics.ListAPIView):
    serializer_class = InstantCashRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return InstantCashRequest.objects.filter(user=self.request.user).order_by("-created_at")



class LoanTermsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        terms = {
            "eligibility": "Valid account, KYC completed, no outstanding charges.",
            "max_amount": "₹50,000",
            "interest_rate": "2% per month",
            "repayment_period": "3 - 6 months",
            "processing_fee": "1% of loan amount",
            "note": "Final approval depends on credit evaluation."
        }
        return Response(terms, status=status.HTTP_200_OK)


# instant-cash approve (admin)
class ApproveLoanView(APIView):
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]

    def post(self, request, pk):
        loan = get_object_or_404(InstantCashRequest, pk=pk)
        if loan.status != InstantCashRequest.STATUS_PENDING:
            return Response({"detail": "Only pending requests can be approved."}, status=status.HTTP_400_BAD_REQUEST)
        loan.status = InstantCashRequest.STATUS_APPROVED
        loan.decided_by = request.user
        loan.decided_at = timezone.now()
        loan.admin_note = request.data.get("admin_note", "")
        loan.save()
        return Response({"detail": "Loan Approved", "id": loan.id})



class RejectLoanView(APIView):
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]

    def post(self, request, pk):
        loan = get_object_or_404(InstantCashRequest, pk=pk)
        if loan.status != InstantCashRequest.STATUS_PENDING:
            return Response({"detail": "Only pending requests can be rejected."}, status=status.HTTP_400_BAD_REQUEST)
        loan.status = InstantCashRequest.STATUS_REJECTED
        loan.decided_by = request.user
        loan.decided_at = timezone.now()
        loan.admin_note = request.data.get("admin_note", "")
        loan.save()
        return Response({"detail": "Loan Rejected", "id": loan.id})






class CreateWarehouseView(APIView):
    def post(self, request, *args, **kwargs):  # ✅ POST (not PUT)
        serializer = WarehouseSerializer(data=request.data)
        if serializer.is_valid():
            delhivery_api_url = "https://track.delhivery.com/api/backend/clientwarehouse/create/"
            token = "0b5ed2687f7fbef238ebe3cffef21daff1dffa53".strip()  # ✅ strip spaces/newlines

            headers = {
                "Accept": "application/json",
                "Authorization": f"Token {token}",
                "Content-Type": "application/json",
            }

            try:
                response = requests.post(
                    delhivery_api_url,
                    headers=headers,
                    json=serializer.validated_data
                )

                # Debug log (can be removed in production)
                print("➡️ Sent to Delhivery:", serializer.validated_data)
                print("➡️ Headers:", headers)
                print("➡️ Response Code:", response.status_code)
                print("➡️ Response Body:", response.text)

                if response.status_code in [200, 201]:
                    return Response(response.json(), status=response.status_code)
                else:
                    return Response(
                        {
                            "error": "Delhivery rejected the request",
                            "status_code": response.status_code,
                            "response": response.text,
                            "sent_data": serializer.validated_data,
                        },
                        status=response.status_code,
                    )

            except requests.exceptions.RequestException as e:
                return Response(
                    {"error": str(e)},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class OrderTrackingTimelineAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id=None):
        # 1️⃣ Get order_id from query or body
        if not order_id:
            order_id = request.query_params.get("order_id") or request.data.get("order_id")

        try:
            order_id = int(order_id)
        except (TypeError, ValueError):
            return Response({"detail": "Invalid order_id"}, status=status.HTTP_400_BAD_REQUEST)

        order = get_object_or_404(Order, id=order_id)

        # 2️⃣ Get local tracking events
        local_events = order.tracking_events.all().order_by("created_at")
        local_timeline = [
            {
                "status": event.status,
                "description": getattr(event, "description", ""),  # optional
                "timestamp": event.created_at,
            } for event in local_events
        ]

        # 3️⃣ Fetch Delhivery scans (optional)
        delhivery_timeline = []
        if order.tracking_number:
            token = getattr(settings, "DELHIVERY_API_KEY", None)
            if token:
                delhivery_url = f"{getattr(settings, 'DELHIVERY_API_URL', 'https://track.delhivery.com/api/v1')}/packages/json/"
                headers = {"Authorization": f"Token {token}", "Content-Type": "application/json"}
                params = {"waybill": order.tracking_number}
                try:
                    resp = requests.get(delhivery_url, headers=headers, params=params, timeout=10)
                    resp.raise_for_status()
                    data = resp.json()
                    scans = data.get("ShipmentData", [{}])[0].get("Shipment", {}).get("Scans", [])
                    for scan in scans:
                        timestamp = scan.get("ScanDetail", {}).get("ScanDateTime")
                        delhivery_timeline.append({
                            "status": scan.get("Status") or "",
                            "description": scan.get("Instructions") or "",
                            "timestamp": timestamp,
                        })
                except Exception:
                    pass

        # 4️⃣ Merge timelines and sort by timestamp
        full_timeline = local_timeline + delhivery_timeline
        full_timeline_sorted = sorted(full_timeline, key=lambda x: x["timestamp"] or "")

        # 5️⃣ Return response
        return Response({
            "order_id": order.id,
            "tracking_number": order.tracking_number,
            "timeline": full_timeline_sorted,
        }, status=status.HTTP_200_OK)


# Low stock view
class StockStatusAPIView(APIView):
    authentication_classes = []  
    permission_classes = []     

    def get(self, request):
        products = Product.objects.filter(is_active=True, is_approved=True)

        data = []
        low_stock_count = 0
        in_stock_count = 0
        out_of_stock_count = 0

        for product in products:
            #Define threshold (default = 100 if not set)
            threshold = 100  
            if product.stock_quantity == 0:
                stock_status = "Out of Stock"
                out_of_stock_count += 1
            elif product.stock_quantity < (0.9 * threshold):
                stock_status = "Low Stock"
                low_stock_count += 1
            else:
                stock_status = "In Stock"
                in_stock_count += 1

            data.append({
                "id": product.id,
                "name": product.name,
                "stock_quantity": product.stock_quantity,
                "stock_status": stock_status
            })

        return Response({
            "summary": {
                "in_stock": in_stock_count,
                "low_stock": low_stock_count,
                "out_of_stock": out_of_stock_count,
                "total_products": products.count()
            },
            "products": data
        }, status=status.HTTP_200_OK)



# ---------------- Customer asks question ---------------- #
class AskQuestionAPIView(generics.CreateAPIView):
    serializer_class = ProductQuestionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        user_profile = UserProfile.objects.get(user=self.request.user)
        serializer.save(user=user_profile)
        return super().perform_create(serializer)


# ---------------- Seller answers question ---------------- #

class AnswerQuestionAPIView(generics.CreateAPIView):
    serializer_class = ProductAnswerSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        # Get vendor profile
        try:
            vendor_profile = VendorProfile.objects.get(user=self.request.user)
        except VendorProfile.DoesNotExist:
            raise PermissionDenied("You are not registered as a seller.")

        question = serializer.validated_data['question']

        # Check if the vendor owns the product
        if question.product.vendor != vendor_profile:
            raise PermissionDenied("You are not allowed to answer questions for this product.")

        # Save the answer
        serializer.save(vendor=vendor_profile)

        # Mark the question as answered
        question.answered = True
        question.save()
class NotificationListView(ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')


class MarkNotificationReadAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk, *args, **kwargs):
        try:
            notification = Notification.objects.get(pk=pk, user=request.user)
            notification.is_read = True
            notification.reason = "marked as read"
            notification.save()
            return Response({'message': 'marked as read'}, status=status.HTTP_200_OK)
        except Notification.DoesNotExist:
            return Response({'error': 'Notification not found'}, status=status.HTTP_404_NOT_FOUND)



from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Category, SubCategory, Brand, Product
from .serializers import BrandSerializer

class CategoryTreePublicView(APIView):
    """
    Public API: Returns categories with nested subcategories and brands.
    Optional product_type filter.
    """
    permission_classes = []  # No authentication

    def get(self, request):
        product_type = request.query_params.get('product_type', None)

        categories = Category.objects.all()
        result = []

        for category in categories:
            subcategories = SubCategory.objects.filter(category=category)
            subcategory_list = []

            for subcat in subcategories:
                # Filter products by subcategory and optional product_type
                products = Product.objects.filter(subcategory=subcat)
                if product_type:
                    products = products.filter(product_type=product_type)

                # Get distinct brands from products
                brand_ids = products.values_list('brand_id', flat=True).distinct()
                brands = Brand.objects.filter(id__in=brand_ids)
                brand_serializer = BrandSerializer(brands, many=True)

                # Only include subcategory if it has brands/products
                if brands.exists():
                    subcategory_list.append({
                        "id": subcat.id,
                        "name": subcat.name,
                        "description": subcat.description,
                        "brands": brand_serializer.data
                    })

            # Only include category if it has subcategories with products
            if subcategory_list:
                result.append({
                    "id": category.id,
                    "name": category.name,
                    "description": category.description,
                    "subcategories": subcategory_list
                })

        return Response(result, status=status.HTTP_200_OK)



class ReviewListCreateAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # List all reviews of logged-in user
        reviews = ProductReview.objects.filter(user=request.user)
        serializer = ProductReviewSerializer(reviews, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ProductReviewSerializer(data=request.data)
        if serializer.is_valid():
            # Fetch UserProfile linked to logged-in User
            user_profile = UserProfile.objects.get(user=request.user)
            serializer.save(user=user_profile)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




class ReviewDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        # Only allow the owner to access
        return get_object_or_404(ProductReview, pk=pk, user=user)

    def get(self, request, pk):
        review = self.get_object(pk, request.user)
        serializer = ProductReviewSerializer(review)
        return Response(serializer.data)

    def put(self, request, pk):
        review = self.get_object(pk, request.user)
        serializer = ProductReviewSerializer(review, data=request.data, partial=False)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        review = self.get_object(pk, request.user)
        serializer = ProductReviewSerializer(review, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        review = self.get_object(pk, request.user)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
