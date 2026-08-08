from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .models import TestRequest


def staff_required(view_func):
    """Restrict a view to is_staff users; 403 for authenticated non-staff."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


# ---------------------------------------------------------------------------
# Patient views
# ---------------------------------------------------------------------------

@login_required
def patient_dashboard(request):
    test_requests = TestRequest.objects.filter(patient=request.user)
    return render(request, 'booking/patient_dashboard.html', {'test_requests': test_requests})


@login_required
def request_test(request):
    if request.method == 'POST':
        test_name = request.POST.get('test_name', '').strip()
        description = request.POST.get('description', '').strip()
        if not test_name:
            messages.error(request, 'Test name is required.')
        else:
            TestRequest.objects.create(
                patient=request.user,
                test_name=test_name,
                description=description,
            )
            messages.success(request, f'Test request for "{test_name}" submitted.')
            return redirect('patient_dashboard')
    return render(request, 'booking/request_test.html')


@login_required
def request_detail(request, pk):
    test_request = get_object_or_404(TestRequest, pk=pk, patient=request.user)
    return render(request, 'booking/request_detail.html', {
        'test_request': test_request,
        'timeline': test_request.get_timeline(),
    })


# ---------------------------------------------------------------------------
# Lab staff views
# ---------------------------------------------------------------------------

@staff_required
def lab_dashboard(request):
    queryset = TestRequest.objects.select_related('patient').all()
    status_filter = request.GET.get('status', '')
    if status_filter:
        queryset = queryset.filter(status=status_filter)
    return render(request, 'booking/lab_dashboard.html', {
        'test_requests': queryset,
        'status_filter': status_filter,
        'status_choices': TestRequest.STATUS_CHOICES,
    })


@staff_required
def advance_status(request, pk):
    test_request = get_object_or_404(TestRequest, pk=pk)
    if request.method == 'POST':
        result_notes = request.POST.get('result_notes', '').strip()
        advanced = test_request.advance(result_notes=result_notes)
        if advanced:
            messages.success(
                request,
                f'Request #{test_request.pk} advanced to "{test_request.get_status_display()}".'
            )
        else:
            messages.info(request, 'This request is already at the final stage.')
        return redirect('lab_dashboard')
    return render(request, 'booking/advance_status.html', {'test_request': test_request})
