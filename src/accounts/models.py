from django.conf import settings
from django.db import models


class City(models.Model):
    name = models.CharField(max_length=120)
    country = models.CharField(max_length=120, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["latitude", "longitude"],
                name="uniq_city_lat_lon",
            )
        ]
    
class WeatherData(models.Model):
    city = models.OneToOneField(City, on_delete=models.CASCADE, related_name="weather")
    temperature = models.FloatField()
    feels_like = models.FloatField()
    humidity = models.FloatField()
    description = models.CharField(max_length=255)
    icon = models.CharField(max_length=50)
    wind_speed = models.FloatField()
    pressure = models.FloatField()
    weather_code = models.IntegerField()
    fetched_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-fetched_at"]

class UserCityCard(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    city = models.ForeignKey(City, on_delete=models.CASCADE)
    position = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "city"],
                name="uniq_user_city_card",
            )
        ]
        ordering = ["position", "created_at"]