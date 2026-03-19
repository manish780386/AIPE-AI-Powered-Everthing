from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # API Schema / Docs
    path('api/schema/',        SpectacularAPIView.as_view(),       name='schema'),
    path('api/docs/',          SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/',         SpectacularRedocView.as_view(url_name='schema'),   name='redoc'),

    # App routes
    path('api/auth/',          include('apps.authentication.urls')),
    path('api/resume/',        include('apps.resume_analyzer.urls')),
    path('api/code/',          include('apps.code_analyzer.urls')),
    path('api/interview/',     include('apps.interview_prep.urls')),
    path('api/study/',         include('apps.study_planner.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/payments/',      include('apps.payments.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)