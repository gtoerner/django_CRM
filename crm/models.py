from django.db import models
from django.contrib.auth.models import User

class Contact(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    company = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Note(models.Model):
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name='notes')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Note for {self.contact} - {self.created_at.strftime('%Y-%m-%d')}"


class Opportunity(models.Model):
    STAGE_NEW_LEAD = 'new_lead'
    STAGE_CONTACTED = 'contacted'
    STAGE_QUOTE_REQUESTED = 'quote_requested'
    STAGE_QUOTE_SENT = 'quote_sent'
    STAGE_FOLLOW_UP = 'follow_up'
    STAGE_WON = 'won'
    STAGE_LOST = 'lost'

    STAGE_CHOICES = [
        (STAGE_NEW_LEAD, 'New Lead'),
        (STAGE_CONTACTED, 'Initial Contact Made'),
        (STAGE_QUOTE_REQUESTED, 'Quotation Requested'),
        (STAGE_QUOTE_SENT, 'Quote Sent'),
        (STAGE_FOLLOW_UP, 'Follow-up Required'),
        (STAGE_WON, 'Order Won'),
        (STAGE_LOST, 'Order Lost'),
    ]

    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name='opportunities')
    name = models.CharField(max_length=200, help_text='A short description, e.g. 2027 soccer uniforms')
    stage = models.CharField(max_length=30, choices=STAGE_CHOICES, default=STAGE_NEW_LEAD)
    estimated_value = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    expected_close_date = models.DateField(null=True, blank=True)
    next_follow_up_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_opportunities')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['next_follow_up_date', '-updated_at']

    def __str__(self):
        return self.name
