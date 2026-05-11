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