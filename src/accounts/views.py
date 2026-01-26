from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .services.geocoding import geocode_city, get_city_by_coordinates
from .forms import SignUpForm, SignInForm, AddCityForm, AddCoordinatesForm
from .services.weather import get_current_weather
from .models import City, UserCityCard, WeatherData
import requests
from datetime import timedelta
from django.utils import timezone


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = SignUpForm()

    return render(request, 'accounts/signup.jinja2', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = SignInForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = SignInForm()

    return render(request, 'accounts/login.jinja2', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


def home_view(request):
    return render(request, 'home.jinja2')


@login_required
def dashboard_view(request):
    weather_data = None
    error_message = None
    cards = []

    # Default fallback location (London, UK)
    lat, lon, city, country = 51.5074, -0.1278, 'London', 'United Kingdom'
    location_source = 'default'

    try:
        # Try to get user's location from IP
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')

        # For localhost, try to get external IP
        if ip in ('127.0.0.1', 'localhost', '::1'):
            try:
                ip_response = requests.get('https://api.ipify.org?format=json', timeout=5)
                if ip_response.status_code == 200:
                    ip = ip_response.json().get('ip')
            except:
                pass

        # Get location from IP
        try:
            geo_response = requests.get(f'http://ip-api.com/json/{ip}', timeout=5)
            if geo_response.status_code == 200:
                geo_data = geo_response.json()
                if geo_data.get('status') == 'success':
                    lat = geo_data.get('lat')
                    lon = geo_data.get('lon')
                    city = geo_data.get('city', 'Unknown')
                    country = geo_data.get('country', '')
                    location_source = 'ip'
        except:
            pass

        current_weather = get_current_weather(float(lat), float(lon), timeout=10.0)
        weather_data = {
            'city': city,
            'country': country,
            'temperature': current_weather['temperature'],
            'feels_like': current_weather['feels_like'],
            'humidity': current_weather['humidity'],
            'description': current_weather['description'],
            'icon': current_weather['icon'],
            'wind_speed': current_weather['wind_speed'],
            'pressure': current_weather['pressure'],
            'location_source': location_source,
            'city_id': None,
            'fetched_at': timezone.now(),
        }

        cards.append(weather_data)

        user_cards = (
            UserCityCard.objects
            .filter(user=request.user)
            .select_related('city')
            .order_by('position', 'created_at')
        )

        for user_card in user_cards:
            city_obj = user_card.city
            city_weather = WeatherData.objects.filter(city=city_obj).first()
            if not city_weather or (city_weather.fetched_at < timezone.now() - timedelta(minutes=15)):
                try:
                    fetched_weather = get_current_weather(float(city_obj.latitude), float(city_obj.longitude), timeout=10.0)
                    city_weather, _created = WeatherData.objects.update_or_create(
                        city=city_obj,
                        defaults={
                            'temperature': fetched_weather['temperature'],
                            'feels_like': fetched_weather['feels_like'],
                            'humidity': fetched_weather['humidity'],
                            'description': fetched_weather['description'],
                            'icon': fetched_weather['icon'],
                            'wind_speed': fetched_weather['wind_speed'],
                            'pressure': fetched_weather['pressure'],
                            'weather_code': fetched_weather['weather_code'],
                        },
                    )
                except requests.RequestException as e:
                    if city_weather is None:
                        cards.append({
                            'city': city_obj.name,
                            'country': city_obj.country,
                            'location_source': 'saved',
                            'city_id': city_obj.id,
                            'fetched_at': None,
                            'icon': 'cloudy',
                            'error_message': f"Weather service unavailable: {e}",
                        })
                        continue
                except (KeyError, ValueError) as e:
                    if city_weather is None:
                        cards.append({
                            'city': city_obj.name,
                            'country': city_obj.country,
                            'location_source': 'saved',
                            'city_id': city_obj.id,
                            'fetched_at': None,
                            'icon': 'cloudy',
                            'error_message': f"Weather data invalid: {e}",
                        })
                        continue

            cards.append({
                'city': city_obj.name,
                'country': city_obj.country,
                'temperature': int(round(city_weather.temperature)),
                'feels_like': int(round(city_weather.feels_like)),
                'humidity': int(round(city_weather.humidity)),
                'description': city_weather.description,
                'icon': city_weather.icon,
                'wind_speed': int(round(city_weather.wind_speed)),
                'pressure': int(round(city_weather.pressure)),
                'location_source': 'saved',
                'city_id': city_obj.id,
                'fetched_at': city_weather.fetched_at,
            })
    except requests.RequestException as e:
        error_message = f"Network error: {str(e)}"
    except (KeyError, ValueError) as e:
        error_message = f"Error parsing weather data: {str(e)}"

    if request.headers.get('HX-Request') == 'true':
        return render(request, 'partials/cards_grid.jinja2', {
            'cards': cards,
        })

    return render(request, 'dashboard.jinja2', {
        'weather': weather_data,
        'cards': cards,
        'error_message': error_message,
    })


@login_required
def add_city_view(request):
    existing_cities = (
        UserCityCard.objects
        .filter(user=request.user)
        .select_related('city')
        .order_by('position', 'created_at')
    )

    if request.method == 'POST':
        form = AddCityForm(request.POST)
        if form.is_valid():
            city_name = form.cleaned_data['city_name'].strip()

            city = City.objects.filter(name__iexact=city_name).first()
            if city is None:
                georesult = geocode_city(city_name)
                if georesult is None:
                    form.add_error('city_name', 'City not found.')
                else:
                    city, _created = City.objects.get_or_create(
                        latitude=georesult['latitude'],
                        longitude=georesult['longitude'],
                        defaults={
                            'name': georesult['city'],
                            'country': georesult['country'],
                        },
                    )

            if city is not None:
                if UserCityCard.objects.filter(user=request.user, city=city).exists():
                    form.add_error('city_name', 'You already added this city.')
                else:
                    UserCityCard.objects.create(user=request.user, city=city)
                    return redirect('dashboard')
    else:
        form = AddCityForm()

    return render(request, 'accounts/add_city.jinja2', {
        'form': form,
        'existing_cities': [uc.city.name for uc in existing_cities],
    })


@login_required
def add_city_by_coords_view(request):
    existing_cities = (
        UserCityCard.objects
        .filter(user=request.user)
        .select_related('city')
        .order_by('position', 'created_at')
    )

    if request.method == 'POST':
        coords_form = AddCoordinatesForm(request.POST)
        if coords_form.is_valid():
            lat = coords_form.cleaned_data['latitude']
            lon = coords_form.cleaned_data['longitude']

            reverse = get_city_by_coordinates(float(lat), float(lon))
            if reverse is not None:
                defaults = {
                    'name': reverse['city'],
                    'country': reverse['country'],
                }
            else:
                defaults = {
                    'name': f"Custom location ({float(lat):.4f}, {float(lon):.4f})",
                    'country': '',
                }


            city, _created = City.objects.get_or_create(
                latitude=lat,
                longitude=lon,
                defaults=defaults,
            )

            if UserCityCard.objects.filter(user=request.user, city=city).exists():
                coords_form.add_error(None, 'You already added this location.')
            else:
                UserCityCard.objects.create(user=request.user, city=city)
                return redirect('dashboard')
    else:
        coords_form = AddCoordinatesForm()

    return render(request, 'accounts/add_city.jinja2', {
        'form': AddCityForm(),
        'coords_form': coords_form,
        'existing_cities': [uc.city.name for uc in existing_cities],
    })

@login_required
@require_POST
def remove_city_view(request, city_id):
    try:
        user_city_card = UserCityCard.objects.get(user=request.user, city_id=city_id)
        user_city_card.delete()
    except UserCityCard.DoesNotExist:
        pass

    if request.headers.get('HX-Request') == 'true':
        # For HTMX, return an empty body so hx-swap="outerHTML" removes just this card.
        return HttpResponse("")

    return redirect('dashboard')


@login_required
def dashboard_card_view(request, city_id):
    UserCityCard.objects.get(user=request.user, city_id=city_id)

    city_obj = City.objects.get(id=city_id)
    city_weather = WeatherData.objects.filter(city=city_obj).first()
    try:
        fetched_weather = get_current_weather(float(city_obj.latitude), float(city_obj.longitude), timeout=10.0)
        city_weather, _created = WeatherData.objects.update_or_create(
            city=city_obj,
            defaults={
                'temperature': fetched_weather['temperature'],
                'feels_like': fetched_weather['feels_like'],
                'humidity': fetched_weather['humidity'],
                'description': fetched_weather['description'],
                'icon': fetched_weather['icon'],
                'wind_speed': fetched_weather['wind_speed'],
                'pressure': fetched_weather['pressure'],
                'weather_code': fetched_weather['weather_code'],
            },
        )
    except requests.RequestException:
        if city_weather is None and request.headers.get('HX-Request') == 'true':
            weather = {
                'city': city_obj.name,
                'country': city_obj.country,
                'location_source': 'saved',
                'city_id': city_obj.id,
                'fetched_at': None,
                'icon': 'cloudy',
                'error_message': 'Weather service unavailable. Please try again.',
            }
            return render(request, 'partials/card.jinja2', {'weather': weather})
        if city_weather is None:
            raise
    except (KeyError, ValueError):
        if city_weather is None and request.headers.get('HX-Request') == 'true':
            weather = {
                'city': city_obj.name,
                'country': city_obj.country,
                'location_source': 'saved',
                'city_id': city_obj.id,
                'fetched_at': None,
                'icon': 'cloudy',
                'error_message': 'Weather data invalid. Please try again.',
            }
            return render(request, 'partials/card.jinja2', {'weather': weather})
        if city_weather is None:
            raise

    weather = {
        'city': city_obj.name,
        'country': city_obj.country,
        'temperature': int(round(city_weather.temperature)),
        'feels_like': int(round(city_weather.feels_like)),
        'humidity': int(round(city_weather.humidity)),
        'description': city_weather.description,
        'icon': city_weather.icon,
        'wind_speed': int(round(city_weather.wind_speed)),
        'pressure': int(round(city_weather.pressure)),
        'location_source': 'saved',
        'city_id': city_obj.id,
        'fetched_at': city_weather.fetched_at,
    }

    if request.headers.get('HX-Request') == 'true':
        return render(request, 'partials/card.jinja2', {'weather': weather})

    return redirect('dashboard')
