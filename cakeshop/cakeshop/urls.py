"""
URL configuration for cakeshop project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from members.views import (
    IndexView, RegisterPage, LoginPage, UserHome, UserLogoutView,
    AdminDashboard, AdminLogin, AdminLogout,
    ProductListView, ProductCreateView, ProductUpdateView, ProductDeleteView,
    AdminUserAddView, AdminUserEditView, AdminUserDeleteView,
    CakeMenuView,
    CartView, AddToCartView, RemoveFromCartView, CheckoutView, ProcessPaymentView, OrderSuccessView,
    OrderListView, OrderUpdateStatusView, OrderInvoiceView, UserOrderListView, CancelOrderView,
    ProductStockListView, ReportsAnalyticsView, OrderDeleteView, ContactView
)

urlpatterns = [
    # Admin site
    path('admin/', admin.site.urls),

    # Public / User Authentication
    path('', IndexView.as_view(), name='index'),
    path('register/', RegisterPage.as_view(), name='register'),
    path("login/", LoginPage.as_view(), name="login"),

    # User Home / Logout
    path("home/", UserHome.as_view(), name="user_home"),
    path('logout/', UserLogoutView.as_view(), name='logout'),

    # Admin Dashboard / Login / Logout
    path("admin-dashboard/", AdminDashboard.as_view(), name="admin_dashboard"),
    path("admin-login/", AdminLogin.as_view(), name="admin_login"),
    path("admin_logout/", AdminLogout.as_view(), name="admin_logout"),

    # Product Management
    path('products/', ProductListView.as_view(), name='product_list'),
    path('products/add/', ProductCreateView.as_view(), name='product_add'),
    path('products/edit/<int:pk>/', ProductUpdateView.as_view(), name='product_edit'),
    path('products/delete/<int:pk>/', ProductDeleteView.as_view(), name='product_delete'),

    # User Management (Admin)
    path("admin-users/", AdminUserAddView.as_view(), name="admin_user_add"),
    path("admin-users/edit/<int:pk>/", AdminUserEditView.as_view(), name="admin_user_edit"),
    path("admin-users/delete/<int:pk>/", AdminUserDeleteView.as_view(), name="admin_user_delete"),

    # Cake Menu
    path('cake_menu/', CakeMenuView.as_view(), name="cake_menu"),

    # Cart / Checkout
    path('add-to-cart/<int:product_id>/', AddToCartView.as_view(), name='add_to_cart'),
    path('cart/', CartView.as_view(), name='cart'),
    path('remove-from-cart/<int:item_id>/', RemoveFromCartView.as_view(), name='remove_from_cart'),
    path('checkout/', CheckoutView.as_view(), name='checkout'),
    path('process-payment/', ProcessPaymentView.as_view(), name='process_payment'),
    path('order-success/', OrderSuccessView.as_view(), name='order_success'),

    # Orders
    path('orders/', OrderListView.as_view(), name='order_list'),
     path('orders/delete/<int:order_id>/', OrderDeleteView.as_view(), name='order_delete'),
    path('orders/<int:pk>/update/', OrderUpdateStatusView.as_view(), name='order_update_status'),
    path('orders/<int:pk>/invoice/', OrderInvoiceView.as_view(), name='order_invoice'),
    path('my-orders/', UserOrderListView.as_view(), name='user_orders'),
    path('cancel-order/<int:order_id>/', CancelOrderView.as_view(), name='cancel_order'),

    # Stock / Reports
    path("stock/", ProductStockListView.as_view(), name="product_stock"),
    path('reports/', ReportsAnalyticsView.as_view(), name='reports'),


        path("contact/", ContactView.as_view(), name="contact"),


] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
