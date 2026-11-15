from django.urls import path
from . import views

urlpatterns = [
    path('', views.contact_list, name='contact_list'),
    path('pipeline/', views.opportunity_list, name='opportunity_list'),
    path('pipeline/new/', views.opportunity_create, name='opportunity_create'),
    path('pipeline/<int:pk>/edit/', views.opportunity_update, name='opportunity_update'),
    path('employees/new/', views.employee_create, name='employee_create'),
    path('contact/<int:pk>/', views.contact_detail, name='contact_detail'),
    path('contact/new/', views.contact_create, name='contact_create'),
    path('contact/<int:pk>/edit/', views.contact_update, name='contact_update'),
    path('contact/<int:pk>/delete/', views.contact_delete, name='contact_delete'),
    path('note/<int:pk>/delete/', views.note_delete, name='note_delete'),
]
