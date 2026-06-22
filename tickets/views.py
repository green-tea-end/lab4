from rest_framework import viewsets, permissions
from .models import Ticket, Comment, UserSettings, TicketFile
from .serializers import TicketSerializer, CommentSerializer
from django.shortcuts import render, get_object_or_404, redirect
from .utils import rate_limit, business_hours_only
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import TicketForm
from django.core.exceptions import PermissionDenied
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

@business_hours_only
@login_required
@rate_limit(key='create_ticket', limit=3, period=60)
def create_ticket(request):
    if request.method == "POST":
        form = TicketForm(request.POST, request.FILES)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.author = request.user
            ticket.save()

            if 'file' in request.FILES:
                TicketFile.objects.create(ticket=ticket, file=request.FILES['file'])
            return redirect('ticket_list')
    else:
        form = TicketForm()
    return render(request, 'ticket_create.html', {'form': form})

def ticket_list(request):
    tickets = Ticket.objects.all()
    status = request.GET.get('status')
    if status:
        tickets = tickets.filter(status=status)
    return render(request, 'ticket_list.html', {'tickets': tickets})

def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    return render(request, 'ticket_detail.html', {'ticket': ticket})

@business_hours_only
@login_required
def edit_ticket(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if not (request.user == ticket.author or request.user.is_staff):
        raise PermissionDenied("У вас нет прав на редактирование.")

    if request.method == "POST":
        form = TicketForm(request.POST, request.FILES, instance=ticket)
        if form.is_valid():
            form.save()
            if request.FILES.get('file'):
                TicketFile.objects.create(ticket=ticket, file=request.FILES['file'])
            return redirect('ticket_detail', pk=pk)
    else:
        form = TicketForm(instance=ticket)
    return render(request, 'ticket_form.html', {'form': form, 'ticket': ticket})

@login_required
@user_passes_test(lambda u: u.is_staff)
def change_status(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status and new_status != ticket.status:
            from .models import TicketHistory
            TicketHistory.objects.create(
                ticket=ticket,
                user=request.user, # Записываем, кто конкретно изменил
                change_description=f"Статус изменен с {ticket.get_status_display()} на {dict(Ticket.STATUS_CHOICES).get(new_status)}"
            )
            ticket.status = new_status
            ticket.save()
    return redirect('ticket_detail', pk=pk)

@login_required
def add_comment(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    if request.method == "POST":
        text = request.POST.get('text')
        Comment.objects.create(ticket=ticket, author=request.user, text=text)
    return redirect('ticket_detail', pk=pk)


@login_required
def profile_view(request):
    settings, created = UserSettings.objects.get_or_create(user=request.user)
    if request.method == "POST":
        settings.receive_notifications = request.POST.get('notifications') == 'on'
        settings.theme = request.POST.get('theme')
        settings.save()
    return render(request, 'profile.html', {'settings': settings})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('ticket_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

class TicketViewSet(viewsets.ModelViewSet):
    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAdminUser]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)