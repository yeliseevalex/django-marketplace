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
from unicodedata import category

from .models import (
    Product,
    Category
)

from .forms import (
    RegisterForm,
    ProductForm,
    CommentForm
)


def home(request):
    products = Product.objects.all().order_by(
        '-created_at'
    )

    query = request.GET.get('q')

    category = request.GET.get('category')

    sort = request.GET.get('sort')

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

    categories = Category.objects.all()

    return render(
        request,
        'marketplace/home.html',
        {
            "products":products,
            "categories": categories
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

    return render(
        request,
        'marketplace/product_detail.html',
        {
            "product": product,
            "comments": comments,
            "form": form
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