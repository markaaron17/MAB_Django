
from django.contrib import admin
from django.urls import path, include
from students.views import portal_dashboard

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', portal_dashboard, name='portal_home'),
    path('students/', include('students.urls')),
    path('teachers/', include('teachers.urls')),
]
