from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser
from .forms import CustomLoginForm
# Register your models here.

class CustomUserAdmin(UserAdmin):
    model=CustomUser
    list_display=('email','first_name','last_name','is_admin','is_active')
    list_filter=('is_admin','is_active')
    search_fields=('email','first_name','last_name')
    ordering=('email',)


    # Fields shown when viewing/editing a user in admin
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name')}),
        ('Permissions', {'fields': ('is_admin', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
    )

    # Fields shown when creating a new user in admin
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2', 'is_admin', 'is_active')}
        ),
    )

admin.site.register(CustomUser, CustomUserAdmin)

admin.site.login_form=CustomLoginForm
admin.site.login_template='admin_panel/admin_login.html'