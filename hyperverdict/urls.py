"""
URL configuration for hyperverdict project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include
from django.views import View

from hyperverdict.views import AboutView, CommonHomeView, ContactView

urlpatterns = [
    path('',CommonHomeView.as_view(),name='home'),
    path('about/', AboutView.as_view(), name='about'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('admin/', admin.site.urls),
    path('accounts/',include('accounts.urls'),name='accounts'),
    path('appointments_api/', include('appointments_api.urls'), name ='appointments_api'),
    path('communications/',include('communications.urls'),name='communications'),
    path('experts/',include('experts.urls'),name='experts'),
    path('reviews/',include('reviews.urls'),name='reviews'),




]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
