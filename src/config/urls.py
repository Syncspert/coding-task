from django.contrib import admin
from django.urls import path, include
from accounts.views import home_view, dashboard_view, add_city_view, add_city_by_coords_view, remove_city_view, dashboard_card_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('dashboard/add/', add_city_view, name='add_city'),
    path('dashboard/add-coords/', add_city_by_coords_view, name='add_city_by_coords'),
    path('dashboard/card/<int:city_id>/', dashboard_card_view, name='dashboard_card'),
    path('dashboard/remove/<int:city_id>/', remove_city_view, name='remove_city'),
    path('', home_view, name='home'),
]
