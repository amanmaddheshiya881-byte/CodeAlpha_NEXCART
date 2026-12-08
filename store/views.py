from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from .forms import RegisterForm, CheckoutForm
from .models import Product, Order, OrderItem

def home(request):
    query = request.GET.get("q", "").strip()
    products = Product.objects.filter(is_active=True).order_by("-created_at")
    if query:
        products = products.filter(name__icontains=query) | products.filter(description__icontains=query)
    return render(request, "store/home.html", {"products": products.distinct(), "query": query})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    return render(request, "store/product_detail.html", {"product": product})

def _cart_data(request):
    cart = request.session.get("cart", {})
    items, total = [], Decimal("0.00")
    for product_id, quantity in cart.items():
        product = Product.objects.filter(pk=product_id, is_active=True).first()
        if product:
            quantity = max(1, int(quantity))
            line_total = product.price * quantity
            items.append({"product": product, "quantity": quantity, "line_total": line_total})
            total += line_total
    return items, total

def cart(request):
    items, total = _cart_data(request)
    return render(request, "store/cart.html", {"items": items, "total": total})

def add_to_cart(request, pk):
    if request.method != "POST":
        return redirect("home")
    product = get_object_or_404(Product, pk=pk, is_active=True)
    cart = request.session.get("cart", {})
    current = int(cart.get(str(pk), 0))
    if current < product.stock:
        cart[str(pk)] = current + 1
        request.session["cart"] = cart
        messages.success(request, f"{product.name} added to your cart.")
    else:
        messages.warning(request, "Requested quantity is not available.")
    return redirect(request.META.get("HTTP_REFERER", "home"))

def remove_from_cart(request, pk):
    if request.method == "POST":
        cart = request.session.get("cart", {})
        cart.pop(str(pk), None)
        request.session["cart"] = cart
    return redirect("cart")

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your account has been created.")
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "store/register.html", {"form": form})

@login_required
def checkout(request):
    items, total = _cart_data(request)
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect("cart")
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user, total=total, **form.cleaned_data
                )
                for item in items:
                    product = Product.objects.select_for_update().get(pk=item["product"].pk)
                    if product.stock < item["quantity"]:
                        messages.error(request, f"Not enough stock for {product.name}.")
                        order.delete()
                        return redirect("cart")
                    product.stock -= item["quantity"]
                    product.save(update_fields=["stock"])
                    OrderItem.objects.create(
                        order=order, product=product, quantity=item["quantity"],
                        unit_price=product.price
                    )
                request.session["cart"] = {}
            messages.success(request, f"Order #{order.pk} placed successfully. Demo checkout: no payment was collected.")
            return redirect("my_orders")
    else:
        form = CheckoutForm()
    return render(request, "store/checkout.html", {"form": form, "items": items, "total": total})

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items__product").order_by("-created_at")
    return render(request, "store/my_orders.html", {"orders": orders})
