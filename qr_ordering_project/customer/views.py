from django.shortcuts import render, get_object_or_404
from core.models import Restaurant, Table
from django.core.exceptions import ObjectDoesNotExist

def menu_view(request, restaurant_id, table_number):
    try:
        restaurant = Restaurant.objects.get(id=restaurant_id)
        table = Table.objects.get(restaurant=restaurant, number=table_number)
    except (ObjectDoesNotExist, ValueError):
        # Admin debugging help: if logged in as restaurant owner, find their actual restaurant
        if request.user.is_authenticated and hasattr(request.user, 'restaurant'):
            correct_id = request.user.restaurant.id
            if str(correct_id) != str(restaurant_id):
                # Perhaps the user is an admin testing old links?
                return render(request, 'restaurant/error.html', {
                    'msg': f'Link Mismatch! You are accessing Restaurant #{restaurant_id}, but your account belongs to Restaurant #{correct_id}.',
                    'action_label': 'Go to my Menu',
                    'action_url': f'/c/{correct_id}/1/'
                })
        
        return render(request, 'restaurant/error.html', {
            'msg': 'Welcome! This establishment is not yet configured for digital ordering. Please check back soon or contact the staff.'
        })
    
    return render(request, 'customer/menu.html', {
        'restaurant': restaurant,
        'table': table,
    })
