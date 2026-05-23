from django.contrib import admin
from django.urls import path 
from .views import ContactUsEmail,arbiter_full_profile,ShowArbiterDetail


urlpatterns = [
    path('email/', ContactUsEmail,name= "ContactUsEmail"),
    path('profile/<int:id>/',arbiter_full_profile,name="arbiter_full_profile"),
    path('detial/<int:id>/',ShowArbiterDetail,name="arbiter_full_profile")
   
]
