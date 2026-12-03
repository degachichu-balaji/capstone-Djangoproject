from django.core.management.base import BaseCommand

from devices.models import Device


SEED_DEVICES = (
	{
		'device_id': 'NP-CHN-RTR-01',
		'device_name': 'Chennai Edge Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.80.1.1',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-BLR-RTR-01',
		'device_name': 'Bengaluru Core Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.80.2.1',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-HYD-RTR-01',
		'device_name': 'Hyderabad WAN Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.80.3.1',
		'status': Device.Status.OFFLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-CBE-RTR-01',
		'device_name': 'Coimbatore Branch Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.80.4.1',
		'status': Device.Status.ONLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-MUM-RTR-01',
		'device_name': 'Mumbai Transit Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.80.5.1',
		'status': Device.Status.ONLINE,
		'location': 'Mumbai',
	},
	{
		'device_id': 'NP-CHN-SW-01',
		'device_name': 'Chennai Access Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.80.1.2',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-BLR-SW-01',
		'device_name': 'Bengaluru Distribution Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.80.2.2',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-HYD-SW-01',
		'device_name': 'Hyderabad Core Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.80.3.2',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-CBE-SW-01',
		'device_name': 'Coimbatore Access Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.80.4.2',
		'status': Device.Status.OFFLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-MUM-SW-01',
		'device_name': 'Mumbai Data Center Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.80.5.2',
		'status': Device.Status.ONLINE,
		'location': 'Mumbai',
	},
	{
		'device_id': 'NP-CHN-SRV-01',
		'device_name': 'Chennai DNS Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.80.1.3',
		'status': Device.Status.OFFLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-BLR-SRV-01',
		'device_name': 'Bengaluru Metrics Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.80.2.3',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-HYD-SRV-01',
		'device_name': 'Hyderabad Application Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.80.3.3',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-CBE-SRV-01',
		'device_name': 'Coimbatore Backup Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.80.4.3',
		'status': Device.Status.ONLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-MUM-SRV-01',
		'device_name': 'Mumbai Database Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.80.5.3',
		'status': Device.Status.OFFLINE,
		'location': 'Mumbai',
	},
)


class Command(BaseCommand):
	help = 'Create the predefined NetPulse devices that do not already exist.'

	def handle(self, *args, **options):
		created_count = 0
		existing_count = 0

		for device_data in SEED_DEVICES:
			defaults = {key: value for key, value in device_data.items() if key != 'device_id'}
			_, created = Device.objects.get_or_create(
				device_id=device_data['device_id'],
				defaults=defaults,
			)
			if created:
				created_count += 1
			else:
				existing_count += 1

		self.stdout.write(
			self.style.SUCCESS(
				f'Created {created_count} devices; {existing_count} already existed; '
				f'current total: {Device.objects.count()}.'
			)
		)