from io import StringIO

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from .admin import DeviceAdmin
from .models import Device


class DeviceModelTests(TestCase):
	def setUp(self):
		self.device = Device.objects.create(
			device_id='NP-001',
			device_name='Core Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.0.2.1',
			location='Primary office',
		)

	def test_status_defaults_to_online(self):
		self.assertEqual(self.device.status, Device.Status.ONLINE)

	def test_device_id_must_be_unique(self):
		with self.assertRaises(IntegrityError), transaction.atomic():
			Device.objects.create(
				device_id='NP-001',
				device_name='Duplicate ID',
				device_type=Device.DeviceType.SWITCH,
				ip_address='192.0.2.2',
				location='Secondary office',
			)

	def test_string_representation(self):
		self.assertEqual(str(self.device), 'NP-001 - Core Router')


class DeviceAdminTests(TestCase):
	def test_device_is_registered_with_expected_admin_options(self):
		self.assertIn(Device, admin.site._registry)
		device_admin = admin.site._registry[Device]
		self.assertIsInstance(device_admin, DeviceAdmin)
		self.assertEqual(
			device_admin.list_display,
			('device_id', 'device_name', 'device_type', 'ip_address', 'status', 'location'),
		)
		self.assertEqual(device_admin.search_fields, ('device_id', 'device_name', 'ip_address'))
		self.assertEqual(device_admin.list_filter, ('device_type', 'status'))
		self.assertEqual(device_admin.ordering, ('device_id',))


class DeviceFrontendTests(TestCase):
	def setUp(self):
		self.router = Device.objects.create(
			device_id='NP-ROUTER',
			device_name='Core Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.0.2.10',
			location='North Office',
		)
		self.switch = Device.objects.create(
			device_id='NP-SWITCH',
			device_name='Floor Switch',
			device_type=Device.DeviceType.SWITCH,
			ip_address='192.0.2.20',
			status=Device.Status.OFFLINE,
			location='South Office',
		)
		self.server = Device.objects.create(
			device_id='NP-SERVER',
			device_name='Metrics Server',
			device_type=Device.DeviceType.SERVER,
			ip_address='192.0.2.30',
			location='North Office',
		)

	def test_dashboard_shows_orm_device_and_location_counts(self):
		response = self.client.get(reverse('devices:dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['total_devices'], 3)
		self.assertEqual(response.context['online_devices'], 2)
		self.assertEqual(response.context['offline_devices'], 1)
		self.assertEqual(response.context['location_count'], 2)
		self.assertTemplateUsed(response, 'devices/dashboard.html')

	def test_inventory_displays_device_fields_and_admin_add_link(self):
		response = self.client.get(reverse('devices:list'))

		self.assertEqual(response.status_code, 200)
		for value in ('NP-ROUTER', 'Core Router', 'Router', '192.0.2.10', 'Online', 'North Office'):
			self.assertContains(response, value)
		self.assertContains(response, reverse('admin:devices_device_add'))

	def test_search_matches_name_id_ip_and_location(self):
		search_cases = (
			('Core Router', 'NP-ROUTER'),
			('NP-SWITCH', 'NP-SWITCH'),
			('192.0.2.30', 'NP-SERVER'),
			('South Office', 'NP-SWITCH'),
		)
		for search_term, expected_id in search_cases:
			with self.subTest(search_term=search_term):
				response = self.client.get(reverse('devices:list'), {'q': search_term})
				self.assertContains(response, expected_id)
				self.assertEqual(response.context['devices'].count(), 1)
				self.assertEqual(response.context['search_term'], search_term)

	def test_type_and_status_filters_can_be_combined(self):
		response = self.client.get(
			reverse('devices:list'),
			{'device_type': Device.DeviceType.SWITCH, 'status': Device.Status.OFFLINE},
		)

		self.assertEqual(response.context['devices'].count(), 1)
		self.assertEqual(response.context['devices'].get(), self.switch)
		self.assertContains(response, 'value="Switch" selected')
		self.assertContains(response, 'value="Offline" selected')

	def test_invalid_filter_values_are_ignored(self):
		response = self.client.get(reverse('devices:list'), {'device_type': 'unknown', 'status': 'unknown'})

		self.assertEqual(response.context['devices'].count(), 3)
		self.assertEqual(response.context['selected_type'], '')
		self.assertEqual(response.context['selected_status'], '')


class EmptyDeviceInventoryTests(TestCase):
	def test_inventory_shows_empty_state_without_devices(self):
		response = self.client.get(reverse('devices:list'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'No devices yet')
		self.assertContains(response, 'Devices added through the admin will appear here.')


class SeedDevicesCommandTests(TestCase):
	def test_seed_creates_expected_device_counts(self):
		call_command('seed_devices', stdout=StringIO())

		self.assertEqual(Device.objects.count(), 15)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.ROUTER).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SWITCH).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SERVER).count(), 5)
		self.assertEqual(Device.objects.filter(status=Device.Status.ONLINE).count(), 11)
		self.assertEqual(Device.objects.filter(status=Device.Status.OFFLINE).count(), 4)
		self.assertEqual(Device.objects.values('location').distinct().count(), 5)

	def test_seed_is_idempotent(self):
		call_command('seed_devices', stdout=StringIO())
		output = StringIO()
		call_command('seed_devices', stdout=output)

		self.assertEqual(Device.objects.count(), 15)
		self.assertIn('Created 0 devices; 15 already existed; current total: 15.', output.getvalue())

	def test_seed_preserves_existing_record_with_matching_id(self):
		learner_device = Device.objects.create(
			device_id='NP-CHN-RTR-01',
			device_name='Learner-owned router',
			device_type=Device.DeviceType.SERVER,
			ip_address='192.168.10.10',
			status=Device.Status.OFFLINE,
			location='Learner lab',
		)
		output = StringIO()

		call_command('seed_devices', stdout=output)
		learner_device.refresh_from_db()

		self.assertEqual(learner_device.device_name, 'Learner-owned router')
		self.assertEqual(learner_device.device_type, Device.DeviceType.SERVER)
		self.assertEqual(learner_device.ip_address, '192.168.10.10')
		self.assertEqual(learner_device.status, Device.Status.OFFLINE)
		self.assertEqual(learner_device.location, 'Learner lab')
		self.assertEqual(Device.objects.count(), 15)
		self.assertIn('Created 14 devices; 1 already existed; current total: 15.', output.getvalue())

	def test_seeded_records_support_requested_orm_filters(self):
		call_command('seed_devices', stdout=StringIO())

		self.assertEqual(Device.objects.all().count(), 15)
		self.assertEqual(Device.objects.filter(status=Device.Status.ONLINE).count(), 11)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.ROUTER).count(), 5)
		self.assertEqual(Device.objects.filter(location='Chennai').count(), 3)
		self.assertEqual(Device.objects.filter(device_name__icontains='server').count(), 5)


class SeededFrontendAndAdminTests(TestCase):
	@classmethod
	def setUpTestData(cls):
		call_command('seed_devices', stdout=StringIO())
		user_model = get_user_model()
		cls.admin_user = user_model.objects.create_superuser(
			username='seed-test-admin',
			email='seed-test-admin@example.com',
			password='isolated-test-password',
		)

	def setUp(self):
		self.client.force_login(self.admin_user)

	def test_seeded_dashboard_and_inventory_show_seed_data(self):
		dashboard = self.client.get(reverse('devices:dashboard'))
		inventory = self.client.get(reverse('devices:list'))

		self.assertEqual(dashboard.context['total_devices'], 15)
		self.assertEqual(dashboard.context['online_devices'], 11)
		self.assertEqual(dashboard.context['offline_devices'], 4)
		self.assertEqual(dashboard.context['location_count'], 5)
		self.assertContains(inventory, 'NP-CHN-RTR-01')
		self.assertContains(inventory, 'Chennai DNS Server')

	def test_seeded_inventory_search_and_type_status_filters(self):
		search_response = self.client.get(reverse('devices:list'), {'q': 'Chennai DNS'})
		filter_response = self.client.get(
			reverse('devices:list'),
			{'device_type': Device.DeviceType.SERVER, 'status': Device.Status.OFFLINE},
		)

		self.assertEqual(search_response.context['devices'].count(), 1)
		self.assertEqual(search_response.context['devices'].get().device_id, 'NP-CHN-SRV-01')
		self.assertEqual(filter_response.context['devices'].count(), 2)
		self.assertContains(filter_response, 'value="Server" selected')
		self.assertContains(filter_response, 'value="Offline" selected')

	def test_admin_search_filters_and_add_device_page(self):
		changelist_url = reverse('admin:devices_device_changelist')
		search_response = self.client.get(changelist_url, {'q': '10.80.1.1'})
		filter_response = self.client.get(
			changelist_url,
			{'device_type__exact': Device.DeviceType.ROUTER, 'status__exact': Device.Status.OFFLINE},
		)
		add_response = self.client.get(reverse('admin:devices_device_add'))

		self.assertEqual(search_response.status_code, 200)
		self.assertEqual(search_response.context['cl'].result_count, 1)
		self.assertEqual(filter_response.context['cl'].result_count, 1)
		self.assertEqual(add_response.status_code, 200)
