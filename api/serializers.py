from rest_framework import serializers
from .models import Category, Product, CartItem, Order,User,Profile
from django.contrib.auth import authenticate



class RegisterSerializer(serializers.ModelSerializer):

    password =serializers.CharField(write_only=True, required=True)
    password2 =serializers.CharField(write_only=True, required=True)

    

    class Meta:
        model = User
        fields=('email', 'first_name', 'last_name', 'password', 'password2')

    def validate(self,data):
        if not data.get('email'):
            raise serializers.ValidationError({
                 "Error":"Email is required"
            })
        if not data.get('password'):
            raise serializers.ValidationError({
                 "Error":"Password is required"
            })

        # ✅ Must return validated data
        #So it can be used with validated_data
        return data
    
            
    def create(self,validate_data):
            validate_data.pop('password2')
            password =validate_data.pop('password')


            user =User(**validate_data)
            user.set_password(password) #hashes the password
            user.save()
            

            return user


'''
Note
Even when your User model uses email as USERNAME_FIELD, Django still uses the parameter 
name username in authenticate() for historical reasons.

'''
class LoginSerializer(serializers.Serializer):
     email =serializers.CharField(required=True)
     password =serializers.CharField(write_only=True, required=True)

     def validate(self,data):
          email =data.get('email')
          password =data.get('password')

          if email and password:
               user=authenticate(username=email,password=password)

               if not user:
                    raise serializers.ValidationError({
                         "Error":"Invalid email or Password"
                    })
          else:
                    raise serializers.ValidationError({
                         "Error":"Both email and password are required"
                    })

        #Assigning user to the json response
          data['user']=user

          return data
     




#We didnt use modelserializer here cause we dont directly need it just wanna serialize
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class ProductSerializer(serializers.ModelSerializer):
    # Accept category by name
    category = serializers.SlugRelatedField(
        slug_field='name',        # maps name to Category
        queryset=Category.objects.all()
    )

    class Meta:
        model = Product
        fields = '__all__'

    def create(self, validated_data):
        category_name = validated_data.pop('category')
        category, _ = Category.objects.get_or_create(name=category_name)
        product = Product.objects.create(category=category, **validated_data)
        return product


class CartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = '__all__'


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'







class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ['id', 'user', 'fname', 'lname', 'email', 'number', 'address', 'Dob', 'profile_img']
        read_only_fields = ['user']  # prevents spoofing another user's profile

    def create(self, validated_data):
        # Securely link the logged-in user to their profile
        user = self.context['request'].user
        return Profile.objects.create(user=user, **validated_data)