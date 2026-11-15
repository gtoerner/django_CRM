from django.contrib import admin
from .models import Contact, Note, Opportunity


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'company', 'email', 'phone', 'user')
    search_fields = ('first_name', 'last_name', 'company', 'email', 'phone')


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('contact', 'created_at', 'updated_at')
    search_fields = ('contact__first_name', 'contact__last_name', 'content')


@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact', 'stage', 'estimated_value', 'next_follow_up_date', 'created_by')
    list_filter = ('stage',)
    search_fields = ('name', 'contact__first_name', 'contact__last_name', 'contact__company')
