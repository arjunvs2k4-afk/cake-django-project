from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, TemplateView
from django.urls import reverse_lazy
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.db.models import Sum, F
from django.utils.timezone import now, timedelta
import pdfkit

from .forms import RegisterForm, LoginForm, ProductForm
from .models import Register, Login, Cake, Product, CartItem, Order
from datetime import datetime
from django.contrib import messages
# ----------------------------
# Public Views
# ----------------------------
class IndexView(View):
    def get(self, request):
        return render(request, "index.html")



class RegisterPage(View):
    def get(self, request, *args, **kwargs):
        form_instance = RegisterForm()
        return render(request, "register.html", {"form": form_instance})

    def post(self, request, *args, **kwargs):
        form_instance = RegisterForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            messages.success(request, "Registration successful!")
            return redirect("login")  # Redirect to login after success
        return render(request, "register.html", {"form": form_instance})



class LoginPage(View):
    def get(self, request, *args, **kwargs):
        form = LoginForm()
        return render(request, "login.html", {"form": form})

    def post(self, request, *args, **kwargs):
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data["user"]
            request.session["user_id"] = user.id
            request.session["user_name"] = user.name
            messages.success(request, "Login successful")
            return redirect("user_home")

        return render(request, "login.html", {"form": form})



class UserHome(View):
    def get(self, request, *args, **kwargs):
        if "user_id" not in request.session:
            return redirect("login")
        username = request.session["user_name"]
        return render(request, "user_home.html", {"username": username})


class UserLogoutView(View):
    def get(self, request, *args, **kwargs):
        logout(request)
        return redirect("index")


# ----------------------------
# Admin Authentication Views
# ----------------------------
class AdminLogin(View):
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "admin123"

    def get(self, request, *args, **kwargs):
        return render(request, "admin_login.html")

    def post(self, request, *args, **kwargs):
        username = request.POST.get("username")
        password = request.POST.get("password")
        if username == self.ADMIN_USERNAME and password == self.ADMIN_PASSWORD:
            request.session["admin_logged_in"] = True
            request.session["admin_name"] = username
            return redirect("admin_dashboard")
        return render(request, "admin_login.html", {"error": "Invalid admin username or password"})


class AdminLogout(View):
    def get(self, request, *args, **kwargs):
        request.session.flush()
        return redirect("index")


# ----------------------------
# Admin Dashboard
# ----------------------------
class AdminDashboard(View):
    def get(self, request, *args, **kwargs):
        total_orders = Order.objects.count()
        total_products = Product.objects.count()
        total_amount = Order.objects.filter(status__in=['pending', 'shipped', 'delivered']) \
            .annotate(order_total=F('product__price') * F('quantity')) \
            .aggregate(total=Sum('order_total'))['total'] or 0
        context = {
            "total_orders": total_orders,
            "total_products": total_products,
            "total_amount": total_amount,
            "year": now().year,
        }
        return render(request, "admin_dashboard.html", context)


# ----------------------------
# User Management (Admin)
# ----------------------------
class AdminUserAddView(View):
    def get(self, request):
        users = Register.objects.all()
        form = RegisterForm()
        return render(request, "admin_add_user.html", {
            "users": users,
            "form": form,
            "edit_mode": False
        })

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            # Save user
            form.save()
            return redirect("admin_user_add")
        
        # If invalid, show errors
        users = Register.objects.all()
        return render(request, "admin_add_user.html", {
            "users": users,
            "form": form,
            "edit_mode": False
        })



class AdminUserEditView(View):
    def get(self, request, pk):
        user = get_object_or_404(Register, id=pk)
        form = RegisterForm(instance=user)
        users = Register.objects.all()
        return render(request, "admin_add_user.html",
                      {"users": users, "form": form, "edit_mode": True, "edit_user": user})

    def post(self, request, pk):
        user = get_object_or_404(Register, id=pk)
        form = RegisterForm(request.POST, instance=user)

        if form.is_valid():
            form.save()  # This will now properly save name, password, phone number, and email
            return redirect("admin_user_add")

        users = Register.objects.all()
        return render(request, "admin_add_user.html",
                      {"users": users, "form": form, "edit_mode": True, "edit_user": user})



class AdminUserDeleteView(View):
    def get(self, request, pk):
        user = get_object_or_404(Register, id=pk)
        user.delete()
        return redirect("admin_user_add")


# ----------------------------
# Product Management
# ----------------------------
class ProductListView(ListView):
    model = Product
    template_name = "product_list.html"
    context_object_name = "products"


class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = "product_add.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["action"] = "Add"
        return context

    success_url = reverse_lazy("product_list")


class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "product_add.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["action"] = "Edit"
        return context

    success_url = reverse_lazy("product_list")


class ProductDeleteView(DeleteView):
    model = Product
    template_name = "product_confirm_delete.html"
    success_url = reverse_lazy("product_list")


class ProductStockListView(ListView):
    model = Product
    template_name = "product_stock.html"
    context_object_name = "products"

    def get_queryset(self):
        return Product.objects.all().order_by("name")


# ----------------------------
# Cake Menu / User Views
# ----------------------------
class CakeMenuView(View):
    def get(self, request):
        context = {
            'birthday_cakes': Product.objects.filter(category='birthday'),
            'wedding_cakes': Product.objects.filter(category='wedding'),
            'cupcakes': Product.objects.filter(category='cupcake'),
            'custom_cakes': Product.objects.filter(category='custom'),
        }
        return render(request, 'cake_menu.html', context)


# ----------------------------
# Cart & Checkout
# ----------------------------

class AddToCartView(View):
    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        cart_item, created = CartItem.objects.get_or_create(product=product)
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        return redirect('cart')


class CartView(View):
    def get(self, request):
        cart_items = CartItem.objects.all()
        total_price = sum(item.total_price() for item in cart_items)
        return render(request, 'cart.html', {'cart_items': cart_items, 'total_price': total_price})

    def post(self, request):
        for key, value in request.POST.items():
            if key.startswith('quantity_'):
                item_id = int(key.split('_')[1])
                cart_item = get_object_or_404(CartItem, id=item_id)
                cart_item.quantity = int(value)
                cart_item.save()
        return redirect('cart')


class RemoveFromCartView(View):
    def get(self, request, item_id):
        item = get_object_or_404(CartItem, id=item_id)
        item.delete()
        return redirect('cart')


class CheckoutView(View):
    def get(self, request):
        cart_items = CartItem.objects.all()
        total_price = sum(item.total_price() for item in cart_items)
        return render(request, 'checkout.html', {'cart_items': cart_items, 'total_price': total_price})


class ProcessPaymentView(View):
    def post(self, request, *args, **kwargs):

      
        name = request.POST.get('customer_name')
        email = request.POST.get('customer_email')
        phone = request.POST.get('customer_phone')
        address = request.POST.get('address')
        payment_method = request.POST.get('payment_method')

    
        user_id = request.session.get("user_id")

        
        cart_items = CartItem.objects.all()
        if not cart_items.exists():
            return redirect('cart')

       
        for item in cart_items:
            product = item.product

            if product.quantity >= item.quantity:
                Order.objects.create(
                    user_id=user_id,       
                    product=product,
                    quantity=item.quantity,
                    customer_name=name,
                    customer_email=email,
                    customer_phone=phone,
                    address=address,
                    payment_method=payment_method,
                    status="pending"
                )

               
                product.quantity -= item.quantity
                product.save()
            else:
                return redirect('cart')

       
        cart_items.delete()

        return redirect('order_success')


class OrderSuccessView(View):
    def get(self, request):
        return render(request, 'order_success.html')


# ----------------------------
# Order Management (Admin)
# ----------------------------
class OrderListView(View):
    def get(self, request):
        orders = Order.objects.all().order_by('-order_date')
        return render(request, 'order_list.html', {'orders': orders})
    
    
class OrderDeleteView(View):
    def post(self, request, order_id):
        order = get_object_or_404(Order, id=order_id)
        order.delete()
        return redirect('order_list')

class OrderUpdateStatusView(View):
    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk)
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES).keys():
            order.status = new_status
            order.save()
        return redirect('order_list')


# ----------------------------
# User Orders
# ----------------------------
class UserOrderListView(View):
    def get(self, request):
        user_id = request.session.get("user_id")

        if not user_id:
            return redirect("login")

        orders = Order.objects.filter(user_id=user_id).order_by("-order_date")
        return render(request, "user_orders.html", {"orders": orders})



class CancelOrderView(View):
    def post(self, request, order_id):
        order = get_object_or_404(Order, id=order_id)
        if order.status == "pending":
            order.status = "cancelled"
            order.save()
        return redirect('user_orders')


# ----------------------------
# PDF Invoice
# ----------------------------
class OrderInvoiceView(View):
    def get(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        html = render_to_string('order_invoice.html', {'order': order})
        pdf = pdfkit.from_string(html, False)
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="invoice_order_{order.id}.pdf"'
        return response


# ----------------------------
# Reports & Analytics
# ----------------------------
class ReportsAnalyticsView(TemplateView):
    template_name = "reports.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = now().date()
        week_ago = today - timedelta(days=6)

        daily_sales = (
            Order.objects.filter(order_date__date__range=[week_ago, today])
            .values('order_date__date')
            .annotate(total=Sum(F('quantity') * F('product__price')))
            .order_by('order_date__date')
        )

        best_selling = (
            Order.objects.values('product__name')
            .annotate(total_sold=Sum('quantity'))
            .order_by('-total_sold')[:10]
        )

        context['daily_sales'] = daily_sales
        context['best_selling'] = best_selling
        return context




class ContactView(View):
    template_name = "contact.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        name = request.POST.get("name")
        email = request.POST.get("email")
        message = request.POST.get("message")

        # For dummy purposes, just show a success message
        messages.success(request, f"Thank you {name}! Your message has been sent.")

        # In a real app, you could save this to a model or send an email
        return render(request, self.template_name)