from django.test import TestCase
from unittest.mock import patch
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import City, UserCityCard

class WeatherServiceTests(TestCase):
	@patch("accounts.services.weather.requests.get")
	def test_weather_parsing(self, mock_get):
		mock_get.return_value.status_code = 200
		mock_get.return_value.json.return_value = {
			"current": {
				"temperature_2m": 21.5,
				"apparent_temperature": 20.0,
				"relative_humidity_2m": 60,
				"weather_code": 1,
				"pressure_msl": 1012,
				"wind_speed_10m": 5.5,
			}
		}
		from .services.weather import get_current_weather
		result = get_current_weather(10, 20)
		self.assertEqual(result["temperature"], 22)
		self.assertEqual(result["feels_like"], 20)
		self.assertEqual(result["humidity"], 60)
		self.assertEqual(result["description"], "Mainly clear")
		self.assertEqual(result["icon"], "sunny")
		self.assertEqual(result["wind_speed"], 6)
		self.assertEqual(result["pressure"], 1012)

class DashboardCardViewTests(TestCase):
	def setUp(self):
		self.user = get_user_model().objects.create_user(username="u1", password="pass12345")
		self.client.force_login(self.user)
		self.city = City.objects.create(name="Paris", country="France", latitude=48.85, longitude=2.35)
		UserCityCard.objects.create(user=self.user, city=self.city)

	@patch("accounts.views.get_current_weather")
	def test_dashboard_card_view_returns_weather(self, mock_weather):
		from .models import WeatherData
		WeatherData.objects.all().delete()
		mock_weather.return_value = {
			"temperature": 18,
			"feels_like": 17,
			"humidity": 55,
			"description": "Clear sky",
			"icon": "sunny",
			"wind_speed": 10,
			"pressure": 1015,
			"weather_code": 0,
		}
		url = reverse("dashboard_card", kwargs={"city_id": self.city.id})
		resp = self.client.get(url, HTTP_HX_REQUEST="true")
		self.assertContains(resp, "Paris")
		self.assertContains(resp, "18°")
		print(resp)

	def test_add_and_remove_city_card(self):
		# Add a new city
		city2 = City.objects.create(name="Berlin", country="Germany", latitude=52.52, longitude=13.405)
		response = self.client.post(reverse("add_city"), {"city_name": "Berlin"})
		self.assertEqual(response.status_code, 302)  # Should redirect to dashboard
		self.assertTrue(UserCityCard.objects.filter(user=self.user, city=city2).exists())

		# Remove the city card
		card = UserCityCard.objects.get(user=self.user, city=city2)
		response = self.client.post(reverse("remove_city", kwargs={"city_id": city2.id}))
		self.assertEqual(response.status_code, 302)  # Should redirect to dashboard
		self.assertFalse(UserCityCard.objects.filter(user=self.user, city=city2).exists()) # City card should be removed
