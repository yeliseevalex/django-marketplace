from itertools import product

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

from .models import (
    Product,
    Category,
    Chat,
    Message
)

from .forms import (
    RegisterForm,
    ProductForm,
    CommentForm,
    ProfileForm
)

from .utils import convert_price

def home(request):
    products = Product.objects.all().order_by(
        '-created_at'
    )

    query = request.GET.get('q')

    category = request.GET.get('category')

    sort = request.GET.get('sort')

    currency = request.GET.get('currency', 'USD')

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

    currency = request.GET.get('currency', 'USD')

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