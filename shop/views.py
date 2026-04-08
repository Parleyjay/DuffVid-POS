from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Category, Order
from .forms import CategoryForm, ProductForm
from django.db.models import Sum
from django.utils import timezone
from datetime import datetime
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required, user_passes_test

# --- POS VIEWS ---


def home(request):
    query = request.GET.get('q')
    category_id = request.GET.get('category')
    products = Product.objects.all()
    if query:
        products = products.filter(name__icontains=query)
    if category_id:
        products = products.filter(category_id=category_id)

    cart = request.session.get('cart', {})
    cart_data = []
    total_price = 0
    for p_id, qty in cart.items():
        try:
            product = Product.objects.get(pk=p_id)
            subtotal = product.price * qty
            total_price += subtotal
            cart_data.append({'id': product.id, 'name': product.name, 'qty': qty, 'subtotal': subtotal})
        except Product.DoesNotExist:
            continue

    context = {
        'products': products,
        'categories': Category.objects.all(),
        'cart_data': cart_data,
        'total_price': total_price,
    }
    return render(request, 'home.html', context)

def add_to_cart(request, pk):
    cart = request.session.get('cart', {})
    qty = int(request.POST.get('quantity', 1))
    cart[str(pk)] = cart.get(str(pk), 0) + qty
    request.session['cart'] = cart
    return redirect('home')

def adjust_cart(request, pk, action):
    cart = request.session.get('cart', {})
    p_id = str(pk)
    if p_id in cart:
        if action == 'add': cart[p_id] += 1
        elif action == 'remove':
            cart[p_id] -= 1
            if cart[p_id] <= 0: del cart[p_id]
    request.session['cart'] = cart
    return redirect('home')

def remove_from_cart(request, pk):
    cart = request.session.get('cart', {})
    if str(pk) in cart: del cart[str(pk)]
    request.session['cart'] = cart
    return redirect('home')

def clear_cart(request):
    request.session['cart'] = {}
    return redirect('home')

def checkout(request):
    cart = request.session.get('cart', {})
    if request.method == "POST" and cart:
        for p_id, qty in cart.items():
            product = get_object_or_404(Product, pk=p_id)
            product.stock -= qty
            product.save()
            Order.objects.create(product=product, quantity=qty, total_price=product.price * qty)
        request.session['cart'] = {}
        return redirect('dashboard')
    return render(request, 'checkout.html', {'cart_items': cart})

# --- MANAGEMENT ---

def add_category(request):
    form = CategoryForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('home')
    return render(request, 'add_category.html', {'form': form})

def add_product(request):
    form = ProductForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('home')
    return render(request, 'add_product.html', {'form': form})

def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if form.is_valid():
        form.save()
        return redirect('home')
    return render(request, 'add_product.html', {'form': form, 'edit_mode': True})

def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        return redirect('home')
    return render(request, 'delete_confirm.html', {'product': product})

def restock_inventory(request):
    if request.method == "POST":
        product = get_object_or_404(Product, pk=request.POST.get('product_id'))
        product.stock += int(request.POST.get('quantity', 0))
        product.save()
        return redirect('low_stock')
    return render(request, 'restock.html', {'items': Product.objects.filter(stock__lt=5)})

# --- REPORTS ---

def dashboard(request):
    today = timezone.now().date()
    orders = Order.objects.filter(ordered_at__date=today).order_by('-ordered_at')
    
    # Calculate revenue
    rev = orders.aggregate(Sum('total_price'))['total_price__sum'] or 0
    
    # NEW: Calculate low stock count (items with less than 5 units)
    low_stock_count = Product.objects.filter(stock__lt=5).count()
    
    context = {
        'total_revenue': rev,
        'total_items_sold': orders.count(),
        'orders': orders,
        'low_stock_count': low_stock_count, # This sends the data to the template
    }
    return render(request, 'dashboard.html', context)


def daily_report(request):
    date_str = request.GET.get('date')
    target_date = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else timezone.now().date()
    sales = Order.objects.filter(ordered_at__date=target_date).values('product__name', 'product__stock').annotate(total_qty=Sum('quantity'), total_revenue=Sum('total_price')).order_by('-total_revenue')
    return render(request, 'daily_report.html', {'sales_data': sales, 'target_date': target_date})

def low_stock_report(request):
    items = Product.objects.filter(stock__lt=5).order_by('-stock')
    return render(request, 'low_stock.html', {'items': items, 'count': items.count()})

# --- STAFF MANAGEMENT ---

@user_passes_test(lambda u: u.is_staff)
def add_user(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'add_user.html', {'form': form})

