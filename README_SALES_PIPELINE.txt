GERA GEAR CRM - SALES PIPELINE

This version adds a company-wide sales pipeline to the existing shared-contact CRM.

FEATURES
- Create multiple sales opportunities for a contact.
- Track each opportunity through these stages:
  1. New Lead
  2. Initial Contact Made
  3. Quotation Requested
  4. Quote Sent
  5. Follow-up Required
  6. Order Won
  7. Order Lost
- Record an estimated deal value, expected close date, next follow-up date,
  and description.
- Search opportunities by opportunity name, customer name, or company.
- Filter opportunities by stage.
- View stage counts and total estimated value of open opportunities.
- All authenticated employees can view and edit all opportunities.
- The original employee who created an opportunity is retained for attribution.
- Open a contact and see its related opportunities; create a new opportunity
  directly from that contact.

INSTALLATION
1. Back up your current project and database.
2. Replace the project files with the contents of this ZIP.
3. Activate the same Python environment used to run the CRM.
4. From the folder containing manage.py, run:

   python manage.py migrate

5. Restart Django:

   python manage.py runserver

The migration creates a new Opportunity table. Existing contacts and notes are
not modified. No existing contact data should be lost.

TESTING
Run:

   python manage.py test crm

The pipeline was syntax-checked in the packaging environment, but Django was not
installed there, so the Django test suite could not be executed before delivery.
