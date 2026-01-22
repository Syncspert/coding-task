from django.contrib import admin
from django.urls import path, include
from accounts.views import home_view, dashboard_view, add_city_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('dashboard/add/', add_city_view, name='add_city'),
    path('', home_view, name='home'),
]
