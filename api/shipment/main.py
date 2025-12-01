import requests
from django.conf import settings
from rest_framework.response import Response
from rest_framework.decorators import api_view
from ..models import Order

DELHIVERY_API_URL = "https://track.delhivery.com/api/v1"

@api_view(['POST'])
def create_shipment(request, order_id):
    order = Order.objects.get(id=order_id)
    if not order:
        return Response({"error": "Order not found"}, status=404)

    shipment_data = {
        "order_id": order.id,
        "shipping_address": order.shipping_address.address_line1,
        "contact_name": order.user.user.first_name + " " + order.user.user.last_name,
        "contact_email": order.user.user.email,
        "contact_phone": order.user.phone_number,
        "total_amount": str(order.total_price),
        "items": [{"product_name": item.product.name, "quantity": item.quantity} for item in order.items.all()],
        "shipment_type": "Normal",
    }

    headers = {
        "Authorization": f"Bearer {settings.DELHIVERY_API_KEY}" 
    }

    try:
        response = requests.post(f"{DELHIVERY_API_URL}/create_shipment", json=shipment_data, headers=headers)
        response_data = response.json()

        if response.status_code == 200 and response_data.get("status") == "success":
            shipment_id = response_data.get("shipment_id")
            tracking_number = response_data.get("tracking_number")

            order.shipping_status = Order.Status.SHIPPED
            order.tracking_number = tracking_number
            order.shipment_id = shipment_id
            order.save()

            return Response({
                "message": "Shipment created successfully",
                "shipment_id": shipment_id,
                "tracking_number": tracking_number,
            }, status=200)

        else:
            return Response({
                "error": response_data.get("error", "Failed to create shipment"),
            }, status=400)

    except requests.exceptions.RequestException as e:
        return Response({
            "error": str(e),
        }, status=500)




@api_view(['GET'])
def track_shipment(request, tracking_number):
    headers = {
        "Authorization": f"Bearer {settings.DELHIVERY_API_KEY}"
    }

    try:
        response = requests.get(f"{DELHIVERY_API_URL}/track/{tracking_number}", headers=headers)
        response_data = response.json()

        if response.status_code == 200 and response_data.get("status") == "success":
            tracking_details = response_data.get("tracking_details", [])
            return Response({"tracking_details": tracking_details}, status=200)

        else:
            return Response({
                "error": response_data.get("error", "Failed to fetch tracking details"),
            }, status=400)

    except requests.exceptions.RequestException as e:
        return Response({
            "error": str(e),
        }, status=500)
