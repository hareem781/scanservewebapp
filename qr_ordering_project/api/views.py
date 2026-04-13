from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from core.models import Restaurant, Table, MenuItem, Order, OrderItem, WaiterRequest, Notification
from .serializers import RestaurantMenuSerializer, OrderSerializer, WaiterRequestSerializer, NotificationSerializer
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

@api_view(['GET'])
def get_menu(request, restaurant_id):
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    serializer = RestaurantMenuSerializer(restaurant)
    return Response(serializer.data)

@api_view(['POST'])
def place_order(request):
    data = request.data
    restaurant_id = data.get('restaurant_id')
    table_number = data.get('table_number')
    items_data = data.get('items', [])
    
    if not all([restaurant_id, table_number, items_data]):
        return Response({'error': 'Missing data'}, status=status.HTTP_400_BAD_REQUEST)
        
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    table = get_object_or_404(Table, restaurant=restaurant, number=table_number)
    
    is_paid = data.get('is_paid', False)
    
    # Calculate total and create order
    total_price = 0
    order = Order.objects.create(
        restaurant=restaurant,
        table=table,
        status='Pending',
        is_paid=is_paid
    )
    
    for item_data in items_data:
        menu_item = get_object_or_404(MenuItem, id=item_data['id'])
        quantity = item_data.get('quantity', 1)
        total_price += menu_item.price * quantity
        OrderItem.objects.create(
            order=order,
            item=menu_item,
            quantity=quantity,
            notes=item_data.get('notes', '')
        )
        
    order.total_price = total_price
    order.save()

    # Create Database Notification
    Notification.objects.create(
        restaurant=restaurant,
        message=f"New order from Table {table.number}",
        type='order'
    )
    
    # Notify restaurant via WebSockets
    serializer = OrderSerializer(order)
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'restaurant_{restaurant.id}',
        {
            'type': 'restaurant_message',
            'msg_type': 'new_order',
            'message': serializer.data
        }
    )

    # Notify global admin
    async_to_sync(channel_layer.group_send)(
        'global_admin_updates',
        {
            'type': 'admin_message',
            'msg_type': 'new_order',
            'message': serializer.data
        }
    )
    
    return Response(serializer.data, status=status.HTTP_201_CREATED)

@api_view(['POST'])
def call_waiter(request):
    data = request.data
    restaurant_id = data.get('restaurant_id')
    table_number = data.get('table_number')
    
    if not all([restaurant_id, table_number]):
        return Response({'error': 'Missing data'}, status=status.HTTP_400_BAD_REQUEST)
        
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    table = get_object_or_404(Table, restaurant=restaurant, number=table_number)
    
    waiter_request = WaiterRequest.objects.create(
        restaurant=restaurant,
        table=table,
        status='Pending'
    )

    # Create Database Notification
    Notification.objects.create(
        restaurant=restaurant,
        message=f"Table {table.number} is calling waiter",
        type='waiter'
    )
    
    # Notify restaurant via WebSockets
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'restaurant_{restaurant.id}',
        {
            'type': 'restaurant_message',
            'msg_type': 'waiter_request',
            'message': {
                'id': waiter_request.id,
                'table_number': table.number,
                'time': waiter_request.timestamp.strftime('%H:%M:%S')
            }
        }
    )

    # Notify global admin
    async_to_sync(channel_layer.group_send)(
        'global_admin_updates',
        {
            'type': 'admin_message',
            'msg_type': 'waiter_request',
            'message': {
                'id': waiter_request.id,
                'restaurant_name': restaurant.name,
                'table_number': table.number,
                'time': waiter_request.timestamp.strftime('%H:%M:%S')
            }
        }
    )
    
    return Response({'status': 'Wait staff notified'}, status=status.HTTP_200_OK)

@api_view(['PATCH'])
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    new_status = request.data.get('status')
    
    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
        return Response({'status': 'updated'})
        
    return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def resolve_waiter_call(request, pk):
    waiter_request = get_object_or_404(WaiterRequest, pk=pk)
    waiter_request.status = 'Resolved'
    waiter_request.save()
    
    # Notify restaurant via WebSockets
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'restaurant_{waiter_request.restaurant.id}',
        {
            'type': 'restaurant_message',
            'msg_type': 'waiter_request_resolved',
            'message': {'id': waiter_request.id}
        }
    )

    # Notify global admin
    async_to_sync(channel_layer.group_send)(
        'global_admin_updates',
        {
            'type': 'admin_message',
            'msg_type': 'waiter_request_resolved',
            'message': {'id': waiter_request.id}
        }
    )
    
    return Response({'status': 'resolved'})

@api_view(['GET'])
def get_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    serializer = OrderSerializer(order)
    return Response(serializer.data)

@api_view(['GET'])
def get_notifications(request):
    restaurant_id = request.GET.get('restaurant_id')
    if not restaurant_id:
        return Response({'error': 'Missing restaurant_id'}, status=400)
    
    notifs = Notification.objects.filter(
        restaurant_id=restaurant_id, 
        is_read=False
    ).order_by('-created_at')[:20]
    
    return Response(NotificationSerializer(notifs, many=True).data)
