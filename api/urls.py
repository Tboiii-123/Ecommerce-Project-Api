from django.urls import path
from . import views

urlpatterns = [

    #Authentication router
      path('auth/register/', views.register_view, name='register'),
    path('auth/login/', views.login_view, name='login'),

    #......PROFILE
    path('user/profile/', views.profile_view, name='profile_view'),


    #......CATEGORY
    path('category/', views.categories, name='category'),


    #......CATEGORY
    path('product/', views.products, name='product'),
    
    
    
]
