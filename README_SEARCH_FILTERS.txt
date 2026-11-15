Gera Gear CRM - Contact Search and Filtering

What's new:
- Search all contacts by customer first name, last name, company, email, or phone.
- Choose a specific search field or search all fields at once.
- Search phone numbers with or without common hyphens, spaces, and parentheses.
- Filter the contact list by the employee who originally created the contact.
- Combine text search and creator filtering.
- Contact results are paginated at 25 per page; search/filter values are preserved while paging.

Installation:
1. Stop the Django development server.
2. Back up your current project folder.
3. Extract this ZIP and copy the included crm app files into your existing project, preserving the folder structure. You may also replace the full project with this ZIP after preserving your local settings and database configuration.
4. Restart the server: python manage.py runserver

No database schema changes or migrations are required.

The Python source files passed compileall syntax compilation in the build environment. Django tests could not be executed here because Django is not installed in the build environment. Run `python manage.py test crm` in your activated Django environment to execute them.
