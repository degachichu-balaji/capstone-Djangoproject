# NetPulse Django Backend

An independent Django backend for the NetPulse network-monitoring scenario. It uses Django's built-in admin and a local SQLite database. It does not connect to another NetPulse application or database.

## Requirements and Setup

Python 3.12.3 was used to create this project. Check your interpreter with `python --version` (or `python3 --version` on Linux/macOS).

Create and activate a virtual environment on Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation scripts, allow it for the current process with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again. On Linux/macOS, use `python3 -m venv .venv` and `source .venv/bin/activate` instead.

## Database and Migrations

The project uses Django's default independent SQLite database at `db.sqlite3` in the workspace root. Apply the included migrations with:

```text
python manage.py migrate
```

When changing models, generate and apply migrations with `python manage.py makemigrations` and `python manage.py migrate`. Check migration state with `python manage.py showmigrations devices`.

## Device Model and ORM

`Device` records have a unique device ID, name, type (Router, Switch, or Server), IP address, status (Online by default, or Offline), location, and automatically assigned creation timestamp.

Start the Django shell with `python manage.py shell`, then use the ORM, for example:

```python
from devices.models import Device

Device.objects.create(
    device_id="NP-001",
    device_name="Core Router",
    device_type=Device.DeviceType.ROUTER,
    ip_address="192.0.2.1",
    location="Primary office",
)
Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.filter(device_type=Device.DeviceType.ROUTER)
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="server")
Device.objects.get(device_id="NP-001")
```

Django translates these ORM operations into SQL: `all()` builds a `SELECT`, `filter()` adds `WHERE` conditions, `count()` issues a count query, and `icontains` performs a case-insensitive substring match. QuerySets are lazy until evaluated, and Django parameterizes values rather than requiring hand-built SQL.

### Seed the Inventory

After applying migrations, run the idempotent seed command:

```text
python manage.py seed_devices
```

The command defines 15 devices: five Routers, five Switches, five Servers; eleven Online and four Offline; across Chennai, Bengaluru, Hyderabad, Coimbatore, and Mumbai. On a fresh database the dashboard will show 15 total devices, 11 online, 4 offline, and 5 locations. Each device is created with `get_or_create` using its unique ID, so rerunning the command does not duplicate or overwrite records. Existing learner records, including a record that already uses a seed ID, are preserved; the command reports how many seed IDs were created, already existed, and the current total.

## Admin

Create an administrator interactively; Django will prompt for the username, email, and password. Do not put credentials in source code:

```text
python manage.py createsuperuser
```

Run the development server with `python manage.py runserver 127.0.0.1:8085`. The overview is at `http://127.0.0.1:8085/`, the inventory is at `http://127.0.0.1:8085/devices/`, and Django Admin is at `http://127.0.0.1:8085/admin/`. The Devices admin supports create, view, edit, and delete operations, with search by device ID/name/IP and filters by type/status.

The frontend uses Django templates and plain CSS. The inventory search matches device name, ID, IP address, or location; type and status filters can be combined and are submitted with GET requests. These pages only read inventory data. Use the Admin interface to add or edit devices.

### Django MTV Request Flow

The request follows Django's Model-Template-View pattern: browser -> URL -> view -> model/ORM -> SQLite -> template -> browser. The URLconf routes the request to a view, the view reads data through the `Device` model and ORM, and the template renders the response.

## Tests and Checks

```text
python manage.py check
python manage.py test
```

## Screenshot Checklist

- [ ] Overview dashboard shows the live total, online, offline, and distinct location counts.
- [ ] Device inventory displays seeded IDs, names, types, addresses, statuses, locations, and creation dates.
- [ ] Search works for name, ID, IP address, and location; type and status filters can be combined and cleared.
- [ ] Django Admin device list search and type/status filters work after signing in.
- [ ] Add Device opens the Django Admin creation form after signing in.