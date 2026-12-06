# UI Prototype / Mockup

The prototype uses a fixed left navigation, a compact top bar and card/table-based content panels.

## Layout

```text
+----------------+------------------------------------------------+
| MediCare       | Good morning, Admin       [bell] [+ Appointment]|
|                +------------------------------------------------+
| Overview       | [Patients] [Doctors] [Appointments] [Pending] |
| Appointments   +------------------------------------------------+
| Doctors        | Recent Appointments       | Available Doctors |
| Patients       | Patient - Doctor - Status | Doctor - Department|
| Prescriptions  | ...                       | ...              |
+----------------+------------------------------------------------+
```

Primary views include:

- Dashboard overview
- Appointment table
- Doctor cards and department filter
- Patient table and search
- Prescription cards and creation form

The implementation is responsive below 720 px and uses the same navigation/data components as the mockup.
