from django.shortcuts import get_object_or_404,render
from django.utils import timezone
from .models import Observation,Station
def home(request):
    return render(request,"app/index.html",{"title":"OAU-MAT","station_count":Station.objects.count(),"active_station_count":Station.objects.filter(status=Station.Status.ACTIVE).count(),"observation_count":Observation.objects.count(),"latest_observations":Observation.objects.select_related("station")[:10],"year":timezone.now().year})
def station_list(request):
    return render(request,"app/station_list.html",{"title":"Weather stations","stations":Station.objects.all(),"year":timezone.now().year})
def station_detail(request,pk):
    station=get_object_or_404(Station,pk=pk)
    return render(request,"app/station_detail.html",{"title":station.name,"station":station,"observations":station.observations.all()[:100],"year":timezone.now().year})
def about(request):
    return render(request,"app/about.html",{"title":"About OAU-MAT","year":timezone.now().year})
def contact(request):
    return render(request,"app/contact.html",{"title":"Contact","year":timezone.now().year})
