import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'qr_ordering_project.settings')
django.setup()

from core.models import Restaurant, Table

r = Restaurant.objects.first()
if r:
    t = Table.objects.filter(restaurant=r).first()
    t_num = t.number if t else 1
    print(f"RES_ID:{r.id}")
    print(f"TABLE_NUM:{t_num}")
else:
    print("NO_RES")
