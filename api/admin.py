from django.contrib import admin

# Register your models here.
from .models import Product,User,Category,Profile


admin.site.register(Product)
admin.site.register(User)
admin.site.register(Category)
admin.site.register(Profile)
