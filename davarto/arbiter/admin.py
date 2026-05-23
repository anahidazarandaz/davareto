from django.contrib import admin
from .models import Specialty,Arbiter,ArbiterConfigration
# Register your models here.

admin.site.register(Specialty)
admin.site.register(Arbiter)
admin.site.register(ArbiterConfigration)