from django.db import models

from django.contrib.auth.models import BaseUserManager, AbstractBaseUser, PermissionsMixin







class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Users must have an email address')
        user = self.model(email=self.normalize_email(email), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)
  


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=50, null=True, blank=True)
    last_name = models.CharField(max_length=50, null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    def __str__(self):
        return self.email


               
class Profile(models.Model):
            
            #Linking the fk to the use models that is imported
            user = models.OneToOneField(User, on_delete=models.CASCADE)
        
        
            fname=models.CharField(max_length=200,blank=True, null=True)
            
            lname=models.CharField(max_length=200,blank=True,null=True)
            
        
            email =models.EmailField(blank=True,null=True)
        
            number =models.CharField(max_length=200,blank=True,null=True)
        
            address =models.CharField(max_length=200, blank=True,null=True)
        
            Dob =models.DateField(blank=True, null=True)
            
            
            #To add a default profile 
            #We use default attribute
            profile_img  =models.ImageField(upload_to='profile',default ='blank.png',blank=True,null=True)



            def __str__(self):
                    
                    return self.lname +''+ self.fname
            





class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, related_name="products", on_delete=models.CASCADE)
    stock = models.PositiveIntegerField(default=0)
    img  =models.ImageField(upload_to='product',default ='blank.png',blank=True,null=True)


    def __str__(self):
        return self.name
    


class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"Order {self.id} by {self.user.username}"


