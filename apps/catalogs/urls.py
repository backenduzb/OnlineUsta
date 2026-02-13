from django.urls import path

from .views import ProfessionListView

urlpatterns = [
    path("professions/", ProfessionListView.as_view(), name="profession-list"),
]
