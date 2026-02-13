from django.urls import path

from .views import CityListView, RegionListView

urlpatterns = [
    path("regions/", RegionListView.as_view(), name="region-list"),
    path("regions/<int:region_id>/cities/", CityListView.as_view(), name="city-list"),
]
