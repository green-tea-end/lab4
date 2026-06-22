from django.contrib import admin
from .models import Ticket, AuditLog, Comment, TicketFile, TicketHistory, UserSettings

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'author', 'updated_at')
    list_filter = ('status', 'created_at')

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'path', 'method', 'result_status', 'timestamp')
    readonly_fields = ('user', 'ip_address', 'path', 'method', 'result_status', 'timestamp')

admin.site.register([Comment, TicketFile, TicketHistory, UserSettings])