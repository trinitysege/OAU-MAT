from django.urls import path
from . import views
urlpatterns=[path("",views.home,name="home"),path("stations/",views.station_list,name="station-list"),path("stations/<int:pk>/",views.station_detail,name="station-detail"),path("about/",views.about,name="about"),path("contact/",views.contact,name="contact")]
