GERA GEAR CRM - CLICKABLE CONTACT SORTING FIX

This update replaces generated sort hyperlinks with small GET forms in each
sortable table heading. Each heading submits sort_by and sort_dir directly to
the contact list view. Search text, search field, and Created By filters are
carried forward.

Behavior:
- Default: Last Name, A-Z.
- Clicking a different sortable heading: that field, A-Z.
- Clicking the currently active heading: reverses A-Z / Z-A.
- The active triangle is rendered from the server's current sort state.
- Sorting remains compatible with search, creator filters, and pagination.

No database migration is required.

After replacing the project files, restart the Django server. The included
Django tests can be run with: python manage.py test crm
