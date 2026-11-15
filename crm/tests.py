from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from urllib.parse import urlsplit, parse_qs

from .models import Contact, Note, Opportunity


class SharedContactsTests(TestCase):
    def setUp(self):
        self.creator = User.objects.create_user(username="creator", password="test-pass-123")
        self.employee = User.objects.create_user(username="employee", password="test-pass-123")
        self.contact = Contact.objects.create(
            user=self.creator, first_name="Taylor", last_name="Example", company="Gera Gear"
        )

    def test_employee_sees_contacts_created_by_other_users(self):
        self.client.login(username="employee", password="test-pass-123")
        response = self.client.get(reverse("contact_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Taylor Example")
        self.assertContains(response, "creator")

    def test_employee_can_view_and_edit_another_users_contact(self):
        self.client.login(username="employee", password="test-pass-123")
        response = self.client.get(reverse("contact_detail", args=[self.contact.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Created By:")
        response = self.client.post(reverse("contact_update", args=[self.contact.pk]), {
            "first_name": "Taylor", "last_name": "Updated", "email": "",
            "phone": "", "company": "Gera Gear",
        })
        self.assertRedirects(response, reverse("contact_detail", args=[self.contact.pk]))
        self.contact.refresh_from_db()
        self.assertEqual(self.contact.last_name, "Updated")
        self.assertEqual(self.contact.user, self.creator)

    def test_employee_can_add_and_delete_notes_on_another_users_contact(self):
        self.client.login(username="employee", password="test-pass-123")
        response = self.client.post(reverse("contact_detail", args=[self.contact.pk]), {"content": "Follow up"})
        self.assertRedirects(response, reverse("contact_detail", args=[self.contact.pk]))
        note = Note.objects.get(contact=self.contact)
        response = self.client.post(reverse("note_delete", args=[note.pk]))
        self.assertRedirects(response, reverse("contact_detail", args=[self.contact.pk]))
        self.assertFalse(Note.objects.filter(pk=note.pk).exists())


class EmployeeAccountManagementTests(TestCase):
    def test_login_page_loads_without_public_registration_link(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Employee accounts are created")
        self.assertNotContains(response, "Register")

    def test_public_registration_endpoint_is_removed(self):
        response = self.client.get('/register/')
        self.assertEqual(response.status_code, 404)

    def test_regular_employee_cannot_create_accounts(self):
        employee = User.objects.create_user(username='regular', password='test-pass-123')
        self.client.login(username='regular', password='test-pass-123')
        response = self.client.get(reverse('employee_create'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_staff_user_can_create_non_staff_employee_account(self):
        admin_user = User.objects.create_user(
            username='crmadmin', password='test-pass-123', is_staff=True
        )
        self.client.login(username='crmadmin', password='test-pass-123')
        response = self.client.post(reverse('employee_create'), {
            'username': 'newhire', 'first_name': 'New', 'last_name': 'Employee',
            'email': 'newhire@example.com', 'password1': 'StrongPass!234',
            'password2': 'StrongPass!234',
        })
        self.assertRedirects(response, reverse('contact_list'))
        created = User.objects.get(username='newhire')
        self.assertEqual(created.first_name, 'New')
        self.assertEqual(created.email, 'newhire@example.com')
        self.assertFalse(created.is_staff)
        self.assertTrue(created.is_active)


class ContactSearchAndFilteringTests(TestCase):
    def setUp(self):
        self.creator = User.objects.create_user(username="salesperson", password="test-pass-123")
        self.other_creator = User.objects.create_user(username="another", password="test-pass-123")
        self.client.login(username="salesperson", password="test-pass-123")
        self.contact = Contact.objects.create(
            user=self.creator,
            first_name="Morgan",
            last_name="Reynolds",
            company="Northstar Athletics",
            email="morgan@northstar.example",
            phone="312-555-0198",
        )
        Contact.objects.create(
            user=self.other_creator,
            first_name="Casey",
            last_name="Jordan",
            company="Lakeview Sports",
            email="casey@lakeview.example",
            phone="773-555-0144",
        )

    def test_search_matches_name_company_email_and_phone(self):
        for term in ("Morgan", "Northstar", "morgan@northstar.example", "312-555-0198", "3125550198"):
            with self.subTest(term=term):
                response = self.client.get(reverse("contact_list"), {"q": term})
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Morgan Reynolds")
                self.assertNotContains(response, "Casey Jordan")

    def test_search_can_be_limited_to_a_selected_field(self):
        response = self.client.get(reverse("contact_list"), {
            "q": "Northstar", "search_field": "company"
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Morgan Reynolds")

        response = self.client.get(reverse("contact_list"), {
            "q": "Northstar", "search_field": "email"
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Morgan Reynolds")

    def test_created_by_filter_limits_contacts_to_selected_creator(self):
        response = self.client.get(reverse("contact_list"), {
            "created_by": str(self.other_creator.pk)
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Casey Jordan")
        self.assertNotContains(response, "Morgan Reynolds")

    def test_search_and_creator_filter_can_be_combined(self):
        response = self.client.get(reverse("contact_list"), {
            "q": "Lakeview", "created_by": str(self.other_creator.pk)
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Casey Jordan")
        self.assertNotContains(response, "Morgan Reynolds")

    def test_contacts_can_be_sorted_by_first_name(self):
        response = self.client.get(reverse("contact_list"), {"sort_by": "first_name"})
        names = [f"{contact.first_name} {contact.last_name}" for contact in response.context["contacts"]]
        self.assertEqual(names[:2], ["Casey Jordan", "Morgan Reynolds"])

    def test_contacts_can_be_sorted_by_company_descending(self):
        response = self.client.get(reverse("contact_list"), {
            "sort_by": "company", "sort_dir": "desc"
        })
        companies = [contact.company for contact in response.context["contacts"]]
        self.assertEqual(companies[:2], ["Northstar Athletics", "Lakeview Sports"])

    def test_contacts_can_be_sorted_by_creator(self):
        response = self.client.get(reverse("contact_list"), {"sort_by": "created_by"})
        creators = [contact.user.username for contact in response.context["contacts"]]
        self.assertEqual(creators[:2], ["another", "salesperson"])

    def test_sort_header_forms_submit_expected_field_and_direction(self):
        response = self.client.get(reverse("contact_list"))
        self.assertEqual(response.status_code, 200)
        for field in ("first_name", "last_name", "company", "created_by"):
            self.assertContains(response, f'name="sort_by" value="{field}"')
        # Active default Last Name toggles to descending; other columns start ascending.
        self.assertContains(response, 'name="sort_dir" value="desc"')
        self.assertContains(response, 'name="sort_dir" value="asc"')

    def test_sort_requests_change_order_and_reverse_on_second_click(self):
        # Default is Last Name A-Z (Jordan, then Reynolds).
        response = self.client.get(reverse("contact_list"))
        self.assertEqual([c.last_name for c in response.context["contacts"]], ["Jordan", "Reynolds"])

        # Simulate submitting the active Last Name header form (toggle to Z-A).
        response = self.client.get(reverse("contact_list"), {
            "sort_by": "last_name", "sort_dir": "desc"
        })
        self.assertEqual(response.context["sort_dir"], "desc")
        self.assertEqual([c.last_name for c in response.context["contacts"]], ["Reynolds", "Jordan"])

        # Clicking it again submits ascending.
        response = self.client.get(reverse("contact_list"), {
            "sort_by": "last_name", "sort_dir": "asc"
        })
        self.assertEqual(response.context["sort_dir"], "asc")
        self.assertEqual([c.last_name for c in response.context["contacts"]], ["Jordan", "Reynolds"])

        # Selecting another column starts A-Z.
        response = self.client.get(reverse("contact_list"), {
            "sort_by": "first_name", "sort_dir": "asc"
        })
        self.assertEqual(response.context["sort_by"], "first_name")
        self.assertEqual(response.context["sort_dir"], "asc")
        self.assertEqual([c.first_name for c in response.context["contacts"]], ["Casey", "Morgan"])

    def test_sort_header_forms_preserve_search_and_creator_filters(self):
        response = self.client.get(reverse("contact_list"), {
            "q": "Morgan", "search_field": "name",
            "created_by": str(self.creator.pk),
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="q" value="Morgan"')
        self.assertContains(response, 'name="search_field" value="name"')
        self.assertContains(response, f'name="created_by" value="{self.creator.pk}"')

    def test_invalid_sort_parameters_fall_back_safely(self):
        response = self.client.get(reverse("contact_list"), {
            "sort_by": "user_password", "sort_dir": "sideways"
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["sort_by"], "last_name")
        self.assertEqual(response.context["sort_dir"], "asc")

    def test_contact_list_is_paginated(self):
        for index in range(25):
            Contact.objects.create(
                user=self.creator, first_name=f"Extra{index}", last_name="Contact"
            )
        response = self.client.get(reverse("contact_list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].paginator.per_page, 25)
        self.assertTrue(response.context["page_obj"].has_next())


class SalesPipelineTests(TestCase):
    def setUp(self):
        self.employee = User.objects.create_user(username='sales', password='test-pass-123')
        self.other_employee = User.objects.create_user(username='colleague', password='test-pass-123')
        self.contact = Contact.objects.create(
            user=self.employee, first_name='Jamie', last_name='Buyer',
            company='Metro Athletics', email='jamie@metro.example'
        )
        self.client.login(username='sales', password='test-pass-123')

    def test_employee_can_create_opportunity_for_shared_contact(self):
        response = self.client.post(reverse('opportunity_create'), {
            'contact': self.contact.pk,
            'name': '2027 team uniforms',
            'stage': 'quote_requested',
            'estimated_value': '4250.00',
            'expected_close_date': '',
            'next_follow_up_date': '',
            'description': 'Quote for the spring season',
        })
        self.assertRedirects(response, reverse('opportunity_list'))
        opportunity = Opportunity.objects.get(name='2027 team uniforms')
        self.assertEqual(opportunity.created_by, self.employee)
        self.assertEqual(opportunity.contact, self.contact)

    def test_pipeline_lists_company_opportunities_and_filters_by_stage(self):
        Opportunity.objects.create(
            contact=self.contact, name='Uniform order', stage='quote_sent',
            estimated_value='1800.00', created_by=self.other_employee
        )
        Opportunity.objects.create(
            contact=self.contact, name='New cap order', stage='new_lead',
            created_by=self.employee
        )
        response = self.client.get(reverse('opportunity_list'), {'stage': 'quote_sent'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Uniform order')
        self.assertNotContains(response, 'New cap order')

    def test_employee_can_update_opportunity_created_by_another_employee(self):
        opportunity = Opportunity.objects.create(
            contact=self.contact, name='Corporate polos', stage='new_lead',
            created_by=self.other_employee
        )
        response = self.client.post(reverse('opportunity_update', args=[opportunity.pk]), {
            'contact': self.contact.pk,
            'name': 'Corporate polos - revised',
            'stage': 'follow_up',
            'estimated_value': '2500.00',
            'expected_close_date': '',
            'next_follow_up_date': '',
            'description': '',
        })
        self.assertRedirects(response, reverse('opportunity_list'))
        opportunity.refresh_from_db()
        self.assertEqual(opportunity.name, 'Corporate polos - revised')
        self.assertEqual(opportunity.created_by, self.other_employee)
