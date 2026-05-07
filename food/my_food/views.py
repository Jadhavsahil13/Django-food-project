from django.shortcuts import render
from django.views.generic import ListView
from .models import Dish
from django.views.generic import DetailView
from .models import Dish,Category
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from .forms import UserRegisterForm, UserLoginForm
#razerpay imports
import razorpay
from django.conf import settings
from django.shortcuts import render, get_object_or_404
from .models import Order
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages





def index(request):
    return render(request, 'indexcopy.html')

def about(request):
    return render(request, 'about.html')

def recipes(request):
    return render(request, 'recipes.html')

def services(request):
    return render(request, 'services.html')

# Service subpages (rendering services page; replace with dedicated templates if added)

def birthday_party(request):
    return render(request, 'birthday_party.html')

def wedding_party(request):
    return render(request, 'wedding_party.html')

def wedding_destination(request):
    return render(request, 'wedding_destination.html')

def contact(request):
    return render(request, 'contact.html')

def single(request):
    return render(request, 'single.html')

def news(request):
    return render(request, 'news.html')






def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('my_food:index')
    else:
        form = UserRegisterForm()
    return render(request, 'register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('/')
    else:
        form = UserLoginForm()
    return render(request, 'login.html', {'form': form})

def user_logout(request):
    logout(request)
    print("hello")
    return redirect('my_food:index')

# my_food/views.py


class DishListView(ListView):
    model = Dish
    template_name = 'dish_list.html'  # use correct path
    context_object_name = 'dishes'

    def get_queryset(self):
        queryset = Dish.objects.all()

        # Filter by category
        category_id = self.request.GET.get('category')
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        # Filter by price range
        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Send all categories to the template for dropdown
        context['categories'] = Category.objects.all()
        return context

# my_food/views.py


class DishDetailView(DetailView):
    model = Dish                        # model to fetch data from
    template_name = 'dish_detail.html'  # template to render
    context_object_name = 'dish'        # name of object in template


from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from .models import Dish, Cart, CartItem, Order, OrderItem, Profile
from django.conf import settings
import razorpay
from django.views.decorators.csrf import csrf_exempt

@login_required
def add_to_cart(request, dish_id):
    dish = get_object_or_404(Dish, id=dish_id)
    quantity = int(request.POST.get('quantity', 1))
    
    # Get or create cart
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    # Get or create cart item
    cart_item, item_created = CartItem.objects.get_or_create(cart=cart, dish=dish)
    if not item_created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()
    
    return redirect('my_food:cart')


@login_required
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'cart.html', {'cart': cart})


@login_required
def place_order(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        if not cart.items.exists():
            return redirect('my_food:cart')

        full_name = request.POST.get('full_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        if not full_name or not phone or not address:
            return render(request, 'place_order.html', { 'cart': cart, 'error': 'All fields are required.' })

        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            phone=phone,
            address=address,
            total_amount=cart.total_amount(),
        )

        for item in cart.items.select_related('dish').all():
            OrderItem.objects.create(
                order=order,
                dish=item.dish,
                quantity=item.quantity,
                price=item.dish.price,
            )

        # Clear cart
        cart.items.all().delete()

        return redirect('my_food:create_razorpay_order', order_id=order.id)
    return render(request, 'place_order.html', { 'cart': cart })


@login_required
def create_razorpay_order(request, order_id):
    order = Order.objects.get(id=order_id, user=request.user)
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    razorpay_order = client.order.create(dict(amount=int(order.total_amount * 100), currency='INR', payment_capture=1))
    order.razorpay_order_id = razorpay_order['id'] if 'id' in razorpay_order else None
    try:
        from django.db import transaction
        with transaction.atomic():
            Order.objects.filter(id=order.id).update()
    except Exception:
        pass

    context = {
        'order': order,
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'razorpay_order': razorpay_order,
    }
    return render(request, 'payment_checkout.html', context)


@csrf_exempt
def razorpay_callback(request):
    if request.method == 'POST':
        payload = request.POST
        # In production, verify signature here using client.utility.verify_payment_signature
        # Update payment/order status accordingly
        return render(request, 'payment_status.html', { 'status': 'success', 'payload': payload })
    return render(request, 'payment_status.html', { 'status': 'failed' })



# my_food/views.py

# views.py


def create_razorpay_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    amount_in_paise = int(order.total_amount * 100)
    payment = client.order.create({
        "amount": amount_in_paise,
        "currency": "INR",
        "payment_capture": "1"
    })

    context = {
        "order": order,
        "payment": payment,
        "amount": order.total_amount,
        "razorpay_id": settings.RAZORPAY_KEY_ID
    }
    return render(request, 'payment.html', context)


@csrf_exempt
def payment_success(request):
    return render(request, 'payment_success.html')


# Orders list and detail
@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at').prefetch_related('items__dish')
    return render(request, 'order_list.html', { 'orders': orders })


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related('items__dish'), id=order_id, user=request.user)
    return render(request, 'order_detail.html', { 'order': order })


@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.can_cancel():
        order.status = 'cancelled'
        order.save()
        messages.success(request, f'Order #{order.id} has been cancelled successfully.')
    else:
        messages.error(request, 'This order cannot be cancelled.')
    return redirect('my_food:order_detail', order_id=order.id)


# Profile view
@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        from .forms import ProfileForm
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('my_food:profile')
    else:
        from .forms import ProfileForm
        form = ProfileForm(instance=profile)
    edit_mode = request.GET.get('edit') == '1' or (request.method == 'POST' and not form.is_valid())
    return render(request, 'profile.html', { 'form': form, 'profile': profile, 'edit_mode': edit_mode })
