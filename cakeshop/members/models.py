from django.db import models

class Register(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    phonenumber = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.name




class Login(models.Model):
    name = models.CharField(max_length=150, unique=True)
    password = models.CharField(max_length=150)

    def __str__(self):
        return self.name


class Cake(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.name



# Product / Cake

class Product(models.Model):
    CATEGORY_CHOICES = [
        ("birthday", "Birthday Cakes"),
        ("wedding", "Wedding Cakes"),
        ("cupcake", "Cupcakes"),
        ("custom", "Custom Cakes"),
    ]

    name = models.CharField(max_length=200)
    flavor = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    weight = models.CharField(max_length=50)
    quantity = models.PositiveIntegerField(default=0)   # 👈 NEW FIELD
    image = models.ImageField(upload_to='cakes/')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)

    def __str__(self):
        return self.name

# Cart item
class CartItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def total_price(self):
        return self.quantity * self.product.price

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

# Order

class Order(models.Model):
    user = models.ForeignKey(Register, on_delete=models.CASCADE, null=True, blank=True) 

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("shipped", "Shipped"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]

    PAYMENT_CHOICES = [
        ("gpay", "Google Pay"),
        ("phonepe", "PhonePe"),
        ("paytm", "Paytm"),
        ("upi", "UPI ID"),
        ("card", "Credit/Debit Card"),
        ("cod", "Cash On Delivery"),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=20)
    address = models.TextField()

    payment_method = models.CharField(max_length=50, choices=PAYMENT_CHOICES, default="cod")

    order_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")

    def total_price(self):
        return self.quantity * self.product.price

    def __str__(self):
        return f"Order #{self.id} - {self.product.name}"
