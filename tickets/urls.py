from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'tickets', views.TicketViewSet)
router.register(r'comments', views.CommentViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path('', views.ticket_list, name='ticket_list'),
    path('create/', views.create_ticket, name='create_ticket'),
    path('ticket/<int:pk>/', views.ticket_detail, name='ticket_detail'),
    path('ticket/<int:pk>/change_status/', views.change_status, name='change_status'),
    path('ticket/<int:pk>/edit/', views.edit_ticket, name='edit_ticket'),
    path('ticket/<int:pk>/comment/', views.add_comment, name='add_comment'),
]