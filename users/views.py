
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib import messages
from .forms import CustomUserCreationForm,CustomLoginForm,UserUpdationForm
from django.contrib.auth import login,logout
from django.contrib.auth.decorators import login_required,user_passes_test
from django.views.decorators.cache import never_cache #,cache_control
from django.urls import is_valid_path  
from django.conf import settings
from .models import CustomUser
from django.http import JsonResponse
from django.views.decorators.http import require_GET

@require_GET
def check_auth(request):
    if request.user.is_authenticated:
        return JsonResponse({'authenticated': True}, status=200)
    else:
        return JsonResponse({'authenticated': False}, status=401)

def admin_required(user):
    return user.is_authenticated and (getattr(user,'is_admin',False) or user.is_superuser)

# @cache_control(no_cache=True, no_store=True, must_revalidate=True)
@never_cache
def admin_login_view(request):
    if request.user.is_authenticated and request.user.is_admin:
        return redirect('user_list')

    # Safely get next URL
    redirect_to = request.POST.get('next') or request.GET.get('next')
    if not is_valid_path(redirect_to):  #  Prevents open redirect
        redirect_to = settings.LOGIN_REDIRECT_URL 

    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_superuser or getattr(user,'is_admin',False):  #  only admins allowed
                login(request, user)
                return redirect('user_list')  # redirect to admin panel
            else:
                messages.error(request, "You are not authorized to access the admin panel.")
                return redirect('login')  # redirect to normal login
        
    else:
        form = CustomLoginForm()
    return render(request, 'admin_panel/admin_login.html', {'form': form,'next': redirect_to})



# @cache_control(no_cache=True, no_store=True, must_revalidate=True)
@never_cache
@login_required
@user_passes_test(admin_required,login_url='login')
def user_list(request):
    search_query = request.GET.get('q')
    if search_query:
        users = CustomUser.objects.filter(is_active=True,email__icontains=search_query)
    else:
        users = CustomUser.objects.filter(is_active=True,is_admin=False)
    return render(request, 'admin_panel/user_list.html', {'users': users})

@never_cache
@login_required
@user_passes_test(admin_required)
def user_add(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'User added successfully.')
            return redirect('user_list')
    else:
        form = CustomUserCreationForm()
    return render(request, 'admin_panel/user_form.html', {'form': form})


# user-edit
@login_required
@never_cache
# @cache_control(no_cache=True, no_store=True, must_revalidate=True)
@user_passes_test(admin_required)
def user_edit(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    if request.method == 'POST':
        form = UserUpdationForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'User updated successfully.')
            return redirect('user_list')
    else:
        form = UserUpdationForm(instance=user)
    return render(request, 'admin_panel/user_form.html', {'form': form})

@never_cache
@login_required
# user-delete
@user_passes_test(admin_required)
def user_delete(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.is_active=False
    user.save()
    messages.success(request, 'User deleted successfully.')
    return redirect('user_list')


# register
# @cache_control(no_cache=True, no_store=True, must_revalidate=True)
@never_cache
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful! You can now log in.')
            return redirect('login')  
        else:
            # Form has errors — messages will be shown from form errors
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()

    return render(request, 'users/register.html', {'form': form})



#  login
# @cache_control(no_cache=True, no_store=True, must_revalidate=True)
@never_cache
def user_login(request):
    if request.user.is_authenticated and request.user.is_admin:
        return redirect('user_list')  
    elif request.user.is_authenticated and not request.user.is_admin:
        return redirect('dashboard')  # Already logged in
    
    # Safely get next URL
    redirect_to = request.POST.get('next') or request.GET.get('next')
    if not is_valid_path(redirect_to):  #  Prevents open redirect
        redirect_to = settings.LOGIN_REDIRECT_URL 


    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        
        if form.is_valid():
            # Authentication passed — login the user
            user = form.get_user()
            login(request, user)
            messages.success(request, f'✅ Welcome back, {request.user.first_name}!')
            if user.is_admin or user.is_superuser:
                return redirect('user_list')
            else:
                return redirect('dashboard')
            
        else:
            # Form has errors — messages are shown via form errors
            messages.error(request, 'Invalid login details. Please try again.')

    else:
        form = CustomLoginForm()

    return render(request, 'users/login.html', {'form': form,'next': redirect_to})   #



# @cache_control(no_cache=True, no_store=True, must_revalidate=True)
@never_cache
@login_required
def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')
    elif request.user.is_admin==True:
        return redirect('user_list')
    else:
        return render(request, 'users/dashboard.html', {
        'user': request.user
    })


# logout
# @cache_control(no_cache=True, no_store=True, must_revalidate=True)
@never_cache
def logout_view(request):
    user=request.user.is_admin
    logout(request)
    if user:
        return redirect('admin_login')
    else:
        return redirect('login')

