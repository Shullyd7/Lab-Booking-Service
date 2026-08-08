from django.contrib import admin
from .models import TestRequest


@admin.register(TestRequest)
class TestRequestAdmin(admin.ModelAdmin):
    list_display = ['pk', 'patient', 'test_name', 'status', 'created_at', 'updated_at']
    list_filter = ['status']
    search_fields = ['patient__username', 'test_name']
    readonly_fields = ['created_at', 'updated_at']
