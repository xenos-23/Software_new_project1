# Process Model: Incremental Development

MediCare follows an incremental process model. It is suitable for a sessional project because the system can be delivered and demonstrated in usable slices:

1. Database and patient module
2. Doctor directory and appointment module
3. Dashboard and status management
4. Prescription and notification modules
5. Testing, CI, documentation and final refinement

## Why Incremental?

Incremental development provides working software early, supports feedback after each increment, and allows features to be added without rewriting the application.

## Alternatives Rejected

- **Waterfall:** too rigid for evolving UI and requirement changes.
- **Pure Agile:** useful, but frequent team ceremonies are unnecessary for this small solo project.
