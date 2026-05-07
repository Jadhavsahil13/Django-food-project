from django.urls import path
from . import views
from .views import DishListView, DishDetailView,add_to_cart,cart_view, place_order, create_razorpay_order, razorpay_callback,payment_success, order_list, order_detail, profile_view, cancel_order, wedding_destination
from django.urls import path
from . import views



app_name = 'my_food'

urlpatterns = [
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('recipes/', views.recipes, name='recipes'),
    path('services/', views.services, name='services'),
    path('services/birthday/', views.birthday_party, name='birthday_party'),
    path('services/wedding/', views.wedding_party, name='wedding_party'),
    path('services/wedding-destination/', views.wedding_destination, name='wedding_destination'),
    path('contact/', views.contact, name='contact'),
    path('single/', views.single, name='single'),
    path('news/', views.news, name='news'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # ✅ Dish list and detail views
    path('dishes/', DishListView.as_view(), name='dish_list'),
    path('dishes/<int:pk>/', DishDetailView.as_view(), name='dish_detail'),
        path('add-to-cart/<int:dish_id>/', add_to_cart, name='add_to_cart'),
            path('cart/', cart_view, name='cart'),
            path('cart/place-order/', place_order, name='place_order'),
            path('payment/create-order/<int:order_id>/', create_razorpay_order, name='create_razorpay_order'),
            
    path('payment/create-order/<int:order_id>/', create_razorpay_order, name='create_razorpay_order'),
    path('payment/callback/', razorpay_callback, name='razorpay_callback'),
    path('payment/success/', views.payment_success, name='payment-success'),

    # Orders
    path('orders/', order_list, name='order_list'),
    path('orders/<int:order_id>/', order_detail, name='order_detail'),
    path('orders/<int:order_id>/cancel/', cancel_order, name='cancel_order'),

    # Profile
    path('profile/', profile_view, name='profile'),



    
]

