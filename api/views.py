from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Category, Product, CartItem, Order,Profile
from .serializers import CategorySerializer, ProductSerializer, CartItemSerializer, OrderSerializer,LoginSerializer,RegisterSerializer,ProfileSerializer

#For JWT
from rest_framework_simplejwt.tokens import RefreshToken




#.............AUTH...........

# -------------------
@api_view(['POST'])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.save()  # create user
        # Just return user info, no tokens
         # You can prefill details if available in request.data
        Profile.objects.create(
            user=user,
            fname=request.data.get('first_name', ''),
            lname=request.data.get('last_name', ''),
            email=request.data.get('email', ''),
        )
        return Response({
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def login_view(request):

    serializer =LoginSerializer(data=request.data)

    if serializer.is_valid():
        user =serializer.validated_data.get('user')


        #Creatinh JWT token
        refresh = RefreshToken.for_user(user)
        access_token =str(refresh.access_token)
        refresh_token = str(refresh)


        return Response({
            "email":user.email,
            "access":access_token,
            "refresh":refresh_token
            
        },status=status.HTTP_200_OK
            )
    
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



#...........PROFILE
# Get logged-in user's profile

@api_view(['GET', 'POST','PUT'])
@permission_classes([IsAuthenticated])
def profile_view(request):
    user = request.user

    # 🔹 Handle GET request — fetch user profile
    if request.method == 'GET':
        try:
            profile = Profile.objects.get(user=user)
            serializer = ProfileSerializer(profile)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Profile.DoesNotExist:
            return Response({"error": "Profile not found"}, status=status.HTTP_404_NOT_FOUND)

    
    
    elif request.method == "PUT":

        try:
            profile = Profile.objects.get(user=user)
        except Profile.DoesNotExist:
            return Response({"error": "Profile not found"}, status=status.HTTP_404_NOT_FOUND)
        
        
        # profile.Dob = request.data.get('Dob', profile.Dob)
        # profile.number = request.data.get('number', profile.number)
        # profile.address = request.data.get('address', profile.address)
        # profile.profile_img = request.data.get('profile_img', profile.profile_img)
        
        serializer = ProfileSerializer(profile, data=request.data, partial=True, context={'request': request})


        if serializer.is_valid():
            serializer.save()
            return Response({"msg": "Profile Updated Successfully",
                             "data":serializer.data},
                              
                               status=status.HTTP_404_NOT_FOUND)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




#..........PRODUCT.........



@api_view(['GET', 'POST'])
def products(request):
    if request.method == "GET":
        products = Product.objects.all()
        # Optional search & filter
        category_id = request.GET.get('category')
        search = request.GET.get('search')
        if category_id:
            products = products.filter(category_id=category_id)
        if search:
            products = products.filter(name__icontains=search)
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)

    elif request.method == "POST":
            

        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)





#.......CATEGORIES........


@api_view(['GET', 'POST'])
def categories(request):
    if request.method == "GET":
        cats = Category.objects.all()
        serializer = CategorySerializer(cats, many=True)
        return Response(serializer.data)
    elif request.method == "POST":
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            
#.......CART MANAGEMENT

@api_view(['POST'])
def add_to_cart(request):
    user = request.user
    product_id = request.data.get('product_id')
    quantity = int(request.data.get('quantity', 1))
    
    product = Product.objects.get(id=product_id)
    cart_item, created = CartItem.objects.get_or_create(user=user, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()
    
    return Response({"msg": f"{quantity} x {product.name} added to cart"})


#.......VIEW CART......
@api_view(['GET'])
def view_cart(request):
    user = request.user
    cart_items = CartItem.objects.filter(user=user)
    serializer = CartItemSerializer(cart_items, many=True)
    return Response(serializer.data)



#....ORDER......

@api_view(['POST'])
def place_order(request):
    user = request.user
    cart_items = CartItem.objects.filter(user=user)
    if not cart_items.exists():
        return Response({"error": "Cart is empty"}, status=400)

    total = sum(item.product.price * item.quantity for item in cart_items)
    order = Order.objects.create(user=user, total_price=total)
    
    # Clear cart
    cart_items.delete()
    return Response({"msg": f"Order {order.id} placed successfully", "total": total})
