from django.db import models
from django.contrib.auth.models import AbstractUser
from django.views.generic import ListView
from django.views.generic import DetailView
from food import settings
from django.db.models.signals import post_save
from django.dispatch import receiver



# Extend User model to add roles
class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'System Admin'),
        ('restaurant', 'Restaurant User'),
        ('enduser', 'End User'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='enduser')
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email


class Restaurant(models.Model):
    name = models.CharField(max_length=200)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'restaurant'})
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    display_picture = models.ImageField(upload_to='restaurant_logos/', blank=True, null=True)
    opening_hours = models.CharField(max_length=200, blank=True)
    contact_number = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# Dish Model (NO ForeignKey to Menu)
class Dish(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to='dishes/', blank=True, null=True)
    category = models.ForeignKey('Category', on_delete=models.SET_NULL, null=True, blank=True)
    availability = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.price}"
    
class DishListView(ListView):
    model = Dish
    template_name = 'my_food/dish_list.html'
    context_object_name = 'dishes'
    

class Menu(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='menus',default=None, null=True, blank=True   )
    title = models.CharField(max_length=200)
    dishes = models.ManyToManyField(Dish, related_name='menus', blank=True)  # M2M stays here

    def __str__(self):
        return f"{self.title} - {self.restaurant.name}"



class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart of {self.user.email}"

    def total_amount(self):
        total = sum(item.subtotal() for item in self.items.all())
        return total

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items',default=None, null=True, blank=True)
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.dish.name}"

    def subtotal(self):
        return self.dish.price * self.quantity


# Order persistence
class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready for Pickup'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    full_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    # Payment tracking
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=256, blank=True, null=True)
    payment_status = models.CharField(max_length=32, default='created')  # created, paid, failed

    def __str__(self):
        return f"Order #{self.id} - {self.user}"

    def can_cancel(self):
        """Check if order can be cancelled (only pending/confirmed orders)"""
        return self.status in ['pending', 'confirmed']


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    dish = models.ForeignKey(Dish, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.dish.name}"

    def subtotal(self):
        return self.price * self.quantity


# User Profile
class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='profiles/', blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"Profile of {self.user.email}"


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        # Ensure profile exists for users created before this feature
        Profile.objects.get_or_create(user=instance)