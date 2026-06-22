from django import forms
from .models import Ticket

class TicketForm(forms.ModelForm):
    file = forms.FileField(required=False)
    class Meta:
        model = Ticket
        fields = ['title', 'description']