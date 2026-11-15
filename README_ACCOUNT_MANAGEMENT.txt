GERA GEAR CRM - EMPLOYEE ACCOUNT MANAGEMENT

Public self-registration has been removed. Visitors cannot create their own CRM accounts.

HOW TO CREATE THE FIRST ADMINISTRATOR
1. On the server, activate the project's Python virtual environment.
2. From the directory containing manage.py, run: python manage.py createsuperuser
3. Follow the prompts to create the initial administrator login.
4. Sign in to the CRM with that account.

HOW TO CREATE EMPLOYEE LOGINS
1. Sign in using an account with Django staff status (the initial superuser qualifies).
2. Click “Create Employee Login” in the top navigation.
3. Enter the employee's username, optional name/email, and password.
4. The new account can sign in and use the CRM, but does not have Django admin access.

Only staff users can access the employee-creation page. Regular employee accounts cannot create additional accounts.

DJANGO ADMIN
Staff users can also visit /admin/ to manage users and other registered admin data. The built-in Django user administration requires staff permissions; use superuser/admin permissions for full user management.

SECURITY NOTE
Use HTTPS in production, keep DEBUG=False, configure a strong secret key outside source control, and ensure ALLOWED_HOSTS is configured for your production hostname.
