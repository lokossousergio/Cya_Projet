from django.contrib import admin

# Register your models here.

from .models import Utilisateurs , Articles , Commandes


admin.site.register(Utilisateurs)
admin.site.register(Articles)
