from django.db.models import Q
from django.shortcuts import render
from .models import Device


def dashboard(request):
	context = {
		'total_devices': Device.objects.count(),
		'online_devices': Device.objects.filter(status=Device.Status.ONLINE).count(),
		'offline_devices': Device.objects.filter(status=Device.Status.OFFLINE).count(),
		'location_count': Device.objects.values('location').distinct().count(),
		'recent_devices': Device.objects.order_by('-created_at')[:5],
	}
	return render(request, 'devices/dashboard.html', context)


def device_list(request):
	search_term = request.GET.get('q', '').strip()
	selected_type = request.GET.get('device_type', '').strip()
	selected_status = request.GET.get('status', '').strip()
	devices = Device.objects.all()

	if search_term:
		devices = devices.filter(
			Q(device_name__icontains=search_term)
			| Q(device_id__icontains=search_term)
			| Q(ip_address__icontains=search_term)
			| Q(location__icontains=search_term)
		)
	if selected_type in Device.DeviceType.values:
		devices = devices.filter(device_type=selected_type)
	else:
		selected_type = ''
	if selected_status in Device.Status.values:
		devices = devices.filter(status=selected_status)
	else:
		selected_status = ''

	context = {
		'devices': devices.order_by('device_id'),
		'search_term': search_term,
		'selected_type': selected_type,
		'selected_status': selected_status,
		'device_types': Device.DeviceType.choices,
		'statuses': Device.Status.choices,
	}
	return render(request, 'devices/device_list.html', context)
