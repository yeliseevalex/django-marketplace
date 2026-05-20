from itertools import product
from statistics import quantiles

from django.contrib.auth.models import User
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)


from django.contrib.auth import (
    login,
    logout
)

from django.contrib.auth.decorators import login_required

from django.contrib.auth.forms import AuthenticationForm

from django.db.models import Q
from django.template.defaultfilters import title
from pyexpat.errors import messages
from unicodedata import category
import random

from .models import (
    Product,
    Category,
    Chat,
    Message,
    PasswordResetCode,
    Order, CartItem, OrderItem
)

from .forms import (
    RegisterForm,
    ProductForm,
    CommentForm,
    ProfileForm,
    PasswordResetRequestForm,
    PasswordResetConfirmForm
)

from .utils import convert_price

from .payment import create_mono_payment
import json
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

def get_user_currency(request):
    if request.user.is_authenticated:
        return request.user.profile.preddered_currency

    return 'USD'


def home(request):
    products = Product.objects.all().order_by(
        '-created_at'
    )

    query = request.GET.get('q')

    category = request.GET.get('category')

    sort = request.GET.get('sort')

    currency = get_user_currency(request)

    for product in products:
        product.converted_price = convert_price(product.price, currency)

    if query:
        products = products.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query)
        )

    if category:
        products = products.filter(
            category_id=category
        )

    if sort == 'price_asc':
        products = products.order_by('price')

    elif sort == 'price_desc':
        products = products.order_by('-price')

    if currency == 'USD':
        price_scale = 1
    elif currency == 'EUR':
        price_scale = 0.8

    categories = Category.objects.all()

    return render(
        request,
        'marketplace/home.html',
        {
            "products":products,
            "categories": categories,
            "currency": currency,
        }
    )

def product_detail(request, pk):
    product = get_object_or_404(
        Product,
        pk=pk
    )

    comments = product.comment_set.all()

    if request.method == "POST":
        if request.user.is_authenticated:

            form = CommentForm(request.POST)

            if form.is_valid():
                comment = form.save(commit=False)

                comment.user = request.user

                comment.product = product

                comment.save()

                return redirect(
                    'product_detail',
                    pk=pk
                )

    else:
        form = CommentForm()

    currency = get_user_currency(request)

    converted_price = convert_price(product.price, currency)

    return render(
        request,
        'marketplace/product_detail.html',
        {
            "product": product,
            "comments": comments,
            "form": form,
            "currency": currency,
            "converted_price": converted_price,
        }
    )

@login_required
def create_products(request):
    if request.user.profile.is_banned:
        return redirect('home')

    if request.method == "POST":

        form = ProductForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            product = form.save(commit=False)

            product.owner = request.user

            product.save()

            return redirect('home')

    else:
        form = ProductForm()

    return render(
        request,
        'marketplace/create_product.html',
        {
            "form": form
        }
    )

@login_required
def edit_product(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        owner=request.user
    )

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product
        )

        if form.is_valid():
            form.save()
            return redirect('product_detail', pk=product.pk)

    else:
        form = ProductForm(instance=product)

    return render(
        request,
        'marketplace/edit_product.html',
        {
            "form": form
        }
    )

@login_required
def like_product(request, pk):
    product = get_object_or_404(
        Product,
        pk=pk
    )

    if request.user in product.likes.all():
        product.likes.remove(request.user)

    else:
        product.likes.add(request.user)

    return redirect(
        'product_detail',
        pk=pk
    )

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()

            login(request, user)

            return redirect('home')

    else:
        form = RegisterForm()

    return render(
        request,
        'marketplace/register.html',
        {
            'form': form
        }
    )

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()

            if user.profile.is_banned:
                return render(
                    request,
                    'marketplace/banned.html',
                    {
                        "reason": user.profile.ban_reason
                    }
                )


            login(request, user)

            return redirect('home')

    else:
        form = AuthenticationForm()

    return render(
        request,
        'marketplace/login.html',
        {
            'form': form
        }
    )

def logout_view(request):
    logout(request)
    return redirect('home')

def password_reset_request(request):
    if request.method == "POST":
        username = request.POST.get('username')

        user = User.objects.filter(username=username).first()

        if user:
            code = str(random.randint(100000, 999999))

            PasswordResetCode.objects.create(
                user=user,
                code=code
            )

            print(f"Reset code for {user.username}: {code}")

        return redirect('password_reset_confirm')

    return render(
        request,
        'marketplace/password_reset_request.html'
    )

def password_reset_confirm(request):
    if request.method == "POST":
        code = request.POST.get('code')
        new_password = request.POST.get('new_password')

        reset_obj = PasswordResetCode.objects.filter(
            code=code
        ).first()

        if reset_obj:
            user = reset_obj.user
            user.set_password(new_password)
            user.save()

            return redirect('login')
    return render(
        request,
        "marketplace/password_reset_confirm.html"
    )

@login_required
def profile_view(request):
    profile = request.user.profile
    products = Product.objects.filter(
        owner=request.user
    )
    products_count = products.count()
    total_likes = sum(
        product.total_likes() for product in products
    )

    return render(
        request,
        'marketplace/profile.html',
        {
            'profile': profile,
            'products': products,
            'products_count': products_count,
            'total_likes': total_likes
        }
    )

@login_required
def edit_profile(request):
    profile = request.user.profile

    if request.method == "POST":
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            form.save()
            return redirect('profile')

    else:
        form = ProfileForm(instance=profile)

    return render(
        request,
        'marketplace/edit_profile.html',
        {
            'form': form
        }
    )

@login_required
def start_chat(request, product_id):
    if request.user.profile.is_banned:
        return redirect('home')

    product = get_object_or_404(Product, id=product_id)

    seller = product.owner

    if request.user == seller:
        return redirect('product_detail', pk=product.id)

    chat = Chat.objects.filter(
        product=product
    ).filter(
        Q(user1=request.user, user2=seller) |
        Q(user1=seller, user2=request.user)
    ).first()

    if not chat:
        chat = Chat.objects.create(
            product=product,
            user1=request.user,
            user2=seller
        )

    return redirect('chat_detail', chat_id=chat.id)

@login_required
def chat_detail(request, chat_id):
    if request.user.profile.is_banned:
        return redirect('home')

    chat = get_object_or_404(Chat, id=chat_id)
    messages = Message.objects.filter(chat=chat).order_by('created_at')

    Message.objects.filter(
        chat=chat
    ).exclude(
        sender=request.user
    ).update(is_read=True)

    if request.method == "POST":
        text = request.POST.get("text")
        if text:
            Message.objects.create(
                chat=chat,
                sender=request.user,
                text=text
            )
            return redirect('chat_detail', chat_id=chat.id)

    return render(
        request,
        'marketplace/chat_detail.html',
        {
            'chat': chat,
            'messages': messages
        }
    )

@login_required
def users_list(request):
    if not request.user.profile.is_moderator:
        return redirect('home')

    users = User.objects.all().order_by('-date_joined')

    return render(
        request,
        'marketplace/users_list.html',
        {
            "users": users
        }
    )

@login_required
def ban_user(request, user_id):
    if not request.user.profile.is_moderator:
        return redirect('home')

    user = get_object_or_404(
        User,
        id=user_id
    )

    if user.profile.is_moderator:
        return redirect('users_list')

    if user == request.user:
        return redirect('users_list')

    user.profile.is_banned = True

    user.profile.ban_reason = "Порушення правил"

    user.profile.save()

    return redirect('users_list')

@login_required
def unban_user(request, user_id):
    if not request.user.profile.is_moderator:
        return redirect('home')

    user = get_object_or_404(
        User,
        id=user_id
    )

    user.profile.is_banned = False

    user.profile.ban_reason = ""

    user.profile.save()

    return redirect('users_list')

@login_required
def buy_product(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id
    )

    order = Order.objects.create(
        user=request.user,
        product=product,
        amount=product.price
    )

    result = create_mono_payment(order)

    order.mono_invoice_id = result.get("invoiceId")
    order.save()

    return redirect(result.get("pageUrl"))


def payment_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    return render(
        request,
        'marketplace/payment_success.html',
        {
            "order": order
        }
    )

# @csrf_exempt
# def mono_webhook(request):
#     data = json.loads(request.body)
#
#     invoice_id = data.get('invoiceId')
#
#     status = data.get('status')
#
#     order = Order.objects.filter(
#         mono_invoice_id=invoice_id
#     ).first()
#
#     if order:
#         if status == "success":
#             order.status = "paid"
#
#         elif status == "failure":
#             order.status = "failed"
#
#         order.save()
#
#     return HttpResponse("OK")

@csrf_exempt
def mono_webhook(request):
    data = json.loads(request.body)

    invoice_id = data.get('invoiceId')

    status = data.get('status')

    order = Order.objects.filter(
        mono_invoice_id=invoice_id
    ).first()

    if not order:
        return HttpResponse("NOT FOUND")

    if status == "success":

        order.status = "paid"
        order.save()

        for item in order.items.all():
            product = item.product
            product.stock -= item.quantity
            if product.stock <= 0:
                product.stock = 0
            product.save()

            CartItem.objects.filter(
                product=product
            ).delete()

        order.user.cart.items.all().delete()

    elif status == "failure":
        order.status = "failed"
        order.save()

    return HttpResponse("OK")


    return HttpResponse("OK")

@login_required
def add_to_cart(requests, product_id):
    product = get_object_or_404(Product, id=product_id)

    if product.stock <= 0:
        return redirect('home')

    cart = requests.user.cart

    item = CartItem.objects.filter(
        cart=cart,
        product=product
    ).first()

    if item:
        item.quantity += 1
        item.save()

    else:
        CartItem.objects.create(
            cart=cart,
            product=product,
        )

    return redirect('cart')

@login_required
def cart_view(request):
    cart = request.user.cart

    items = cart.items.all()

    total = 0

    for item in items:
        total += item.product.price * item.quantity

    return render(
        request,
        "marketplace/cart.html",
        {
            "items": items,
            "total": total,
        }
    )

@login_required
def checkout(request):
    cart = request.user.cart

    items = cart.items.all()

    if not items:
        return redirect('cart')

    total = 0

    for item in items:
        if item.quantity > item.product.stock:
            return redirect('cart')

        total += item.product.price * item.quantity

    order = Order.objects.create(
        user=request.user,
        total_price=total
    )

    for item in items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            seller=item.product.owner,
            quantity=item.quantity,
            price=item.product.price,
        )

    result = create_mono_payment(order)

    order.mono_invoice_id = result.get("invoiceId")
    order.save()

    return redirect(result.get("pageUrl"))

@login_required
def purchase_history(request):
    orders = request.user.orders.filter(
        # status="paid"
        status='created'
    )

    return render(
        request,
        'marketplace/purchase_history.html',
        {
            "orders": orders
        }
    )


@login_required
def sales_history(request):
    sales = OrderItem.objects.filter(
        seller=request.user,
        # status="paid"
        status='created'
    )

    return render(
        request,
        'marketplace/sales_history.html',
        {
            "sales": sales
        }
    )