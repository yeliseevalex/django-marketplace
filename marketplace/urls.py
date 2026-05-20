from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('product/<int:pk>', views.product_detail, name='product_detail'),
    path('create/', views.create_products, name='create_product'),
    path('like/<int:pk>/', views.like_product, name='like_product'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('password_reset_request/', views.password_reset_request, name='password_reset_request'),
    path('password_reset_confirm/', views.password_reset_confirm, name='password_reset_confirm'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('chat/start/<int:product_id>/', views.start_chat, name='start_chat'),
    path('chat/<int:chat_id>/', views.chat_detail, name='chat_detail'),
    path('moderation/users/', views.users_list, name='users_list'),
    path('moderation/ban/<int:user_id>/', views.ban_user, name='ban_user'),
    path('moderation/unban/<int:user_id>/', views.unban_user, name='unban_user'),
    path("buy/<int:product_id>/", views.buy_product, name='buy_product'),
    path("payment/success/<int:order_id>/", views.payment_success, name='payment_success'),
    path("payment/webhook/", views.mono_webhook, name='mono_webhook'),
    path("cart/", views.cart_view, name='cart'),
    path("add-to-cart/<int:product_id>/", views.add_to_cart, name='add_to_cart'),
    path("edit-product/<int:product_id>/", views.edit_product, name='edit_product'),
    path("checkout/", views.checkout, name='checkout'),
    path("purchase-history/", views.purchase_history, name='purchase_history'),
    path("sales-history/", views.sales_history, name='sales_history'),
]