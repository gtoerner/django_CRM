from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q, Value
from django.db.models.functions import Replace
from django.utils.http import urlencode
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Contact, Note, Opportunity
from .forms import ContactForm, NoteForm, EmployeeCreationForm, OpportunityForm

@user_passes_test(lambda user: user.is_authenticated and user.is_staff)
def employee_create(request):
    """Allow authorized CRM administrators to create employee logins."""
    if request.method == 'POST':
        form = EmployeeCreationForm(request.POST)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f'Employee account created for {employee.username}.')
            return redirect('contact_list')
    else:
        form = EmployeeCreationForm()
    return render(request, 'crm/employee_form.html', {'form': form})

@login_required
def contact_list(request):
    """Show all company contacts with searchable fields and useful filters."""
    contacts = Contact.objects.select_related('user').all()

    search_term = request.GET.get('q', '').strip()
    search_field = request.GET.get('search_field', 'all').strip()
    created_by = request.GET.get('created_by', '').strip()
    sort_by = request.GET.get('sort_by', 'last_name').strip()
    sort_dir = request.GET.get('sort_dir', 'asc').strip()

    # Only allow known fields to be used in ORDER BY expressions.
    sort_fields = {
        'first_name': ('first_name', 'last_name', 'pk'),
        'last_name': ('last_name', 'first_name', 'pk'),
        'company': ('company', 'last_name', 'first_name', 'pk'),
        'created_by': ('user__first_name', 'user__last_name', 'user__username', 'last_name', 'first_name', 'pk'),
    }
    if sort_by not in sort_fields:
        sort_by = 'last_name'
    if sort_dir not in ('asc', 'desc'):
        sort_dir = 'asc'

    normalized_phone = Replace(
        Replace(Replace(Replace('phone', Value('-'), Value('')), Value(' '), Value('')),
                Value('('), Value('')), Value(')'), Value('')
    )
    digits_only = ''.join(character for character in search_term if character.isdigit())
    phone_search = Q(phone__icontains=search_term)
    if digits_only:
        contacts = contacts.annotate(normalized_phone=normalized_phone)
        phone_search |= Q(normalized_phone__icontains=digits_only)

    search_fields = {
        'name': Q(first_name__icontains=search_term) | Q(last_name__icontains=search_term),
        'company': Q(company__icontains=search_term),
        'email': Q(email__icontains=search_term),
        'phone': phone_search,
        'all': (
            Q(first_name__icontains=search_term)
            | Q(last_name__icontains=search_term)
            | Q(company__icontains=search_term)
            | Q(email__icontains=search_term)
            | phone_search
        ),
    }
    if search_term:
        contacts = contacts.filter(search_fields.get(search_field, search_fields['all']))

    if created_by.isdigit():
        contacts = contacts.filter(user_id=int(created_by))

    # Keep the creator filter limited to employees who have entered contacts.
    creator_ids = Contact.objects.values_list('user_id', flat=True).distinct()
    creators = User.objects.filter(pk__in=creator_ids).order_by(
        'first_name', 'last_name', 'username'
    )

    ordering = sort_fields[sort_by]
    if sort_dir == 'desc':
        ordering = tuple(f'-{field}' for field in ordering)
    contacts = contacts.order_by(*ordering)

    paginator = Paginator(contacts, 25)
    page_obj = paginator.get_page(request.GET.get('page'))
    query_params = request.GET.copy()
    query_params.pop('page', None)

    # Header forms submit the requested field and direction directly to this view.
    # Selecting a new column starts A-Z; selecting the active column toggles direction.
    sort_directions = {}
    for field_name in ('first_name', 'last_name', 'company', 'created_by'):
        sort_directions[field_name] = (
            'desc' if sort_by == field_name and sort_dir == 'asc' else 'asc'
        )

    return render(request, 'crm/contact_list.html', {
        'contacts': page_obj.object_list,
        'page_obj': page_obj,
        'search_term': search_term,
        'search_field': search_field,
        'created_by': created_by,
        'creators': creators,
        'sort_by': sort_by,
        'sort_dir': sort_dir,
        'sort_directions': sort_directions,
        'query_string': urlencode(query_params),
    })

@login_required
def contact_detail(request, pk):
    contact = get_object_or_404(Contact.objects.select_related('user'), pk=pk)
    notes = contact.notes.all()
    
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.contact = contact
            note.save()
            messages.success(request, 'Note added successfully!')
            return redirect('contact_detail', pk=pk)
    else:
        form = NoteForm()
    
    return render(request, 'crm/contact_detail.html', {
        'contact': contact,
        'notes': notes,
        'form': form
    })

@login_required
def contact_create(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.user = request.user
            contact.save()
            messages.success(request, 'Contact created successfully!')
            return redirect('contact_detail', pk=contact.pk)
    else:
        form = ContactForm()
    return render(request, 'crm/contact_form.html', {'form': form, 'action': 'Create'})

@login_required
def contact_update(request, pk):
    contact = get_object_or_404(Contact.objects.select_related('user'), pk=pk)
    if request.method == 'POST':
        form = ContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, 'Contact updated successfully!')
            return redirect('contact_detail', pk=pk)
    else:
        form = ContactForm(instance=contact)
    return render(request, 'crm/contact_form.html', {'form': form, 'action': 'Update'})

@login_required
def contact_delete(request, pk):
    contact = get_object_or_404(Contact.objects.select_related('user'), pk=pk)
    if request.method == 'POST':
        contact.delete()
        messages.success(request, 'Contact deleted successfully!')
        return redirect('contact_list')
    return render(request, 'crm/contact_confirm_delete.html', {'contact': contact})

@login_required
def note_delete(request, pk):
    note = get_object_or_404(Note, pk=pk)
    contact_pk = note.contact.pk
    if request.method == 'POST':
        note.delete()
        messages.success(request, 'Note deleted successfully!')
        return redirect('contact_detail', pk=contact_pk)
    return render(request, 'crm/note_confirm_delete.html', {'note': note})


@login_required
def opportunity_list(request):
    """Company-wide sales pipeline with search and stage filtering."""
    opportunities = Opportunity.objects.select_related('contact', 'created_by').all()
    stage = request.GET.get('stage', '').strip()
    search_term = request.GET.get('q', '').strip()

    if stage in dict(Opportunity.STAGE_CHOICES):
        opportunities = opportunities.filter(stage=stage)
    else:
        stage = ''

    if search_term:
        opportunities = opportunities.filter(
            Q(name__icontains=search_term)
            | Q(contact__first_name__icontains=search_term)
            | Q(contact__last_name__icontains=search_term)
            | Q(contact__company__icontains=search_term)
        )

    paginator = Paginator(opportunities, 25)
    page_obj = paginator.get_page(request.GET.get('page'))
    query_params = request.GET.copy()
    query_params.pop('page', None)

    stage_summary = [
        {'key': key, 'label': label, 'count': Opportunity.objects.filter(stage=key).count()}
        for key, label in Opportunity.STAGE_CHOICES
    ]
    total_value = sum(
        (item.estimated_value or 0 for item in Opportunity.objects.exclude(
            stage__in=[Opportunity.STAGE_WON, Opportunity.STAGE_LOST]
        )),
        0,
    )

    return render(request, 'crm/opportunity_list.html', {
        'opportunities': page_obj.object_list,
        'page_obj': page_obj,
        'stage': stage,
        'search_term': search_term,
        'stage_choices': Opportunity.STAGE_CHOICES,
        'stage_summary': stage_summary,
        'open_pipeline_value': total_value,
        'query_string': urlencode(query_params),
    })


@login_required
def opportunity_create(request):
    initial = {}
    contact_id = request.GET.get('contact')
    if contact_id and contact_id.isdigit() and Contact.objects.filter(pk=int(contact_id)).exists():
        initial['contact'] = int(contact_id)

    if request.method == 'POST':
        form = OpportunityForm(request.POST)
        if form.is_valid():
            opportunity = form.save(commit=False)
            opportunity.created_by = request.user
            opportunity.save()
            messages.success(request, 'Sales opportunity created successfully.')
            return redirect('opportunity_list')
    else:
        form = OpportunityForm(initial=initial)
    return render(request, 'crm/opportunity_form.html', {'form': form, 'action': 'Create'})


@login_required
def opportunity_update(request, pk):
    opportunity = get_object_or_404(Opportunity.objects.select_related('contact', 'created_by'), pk=pk)
    if request.method == 'POST':
        form = OpportunityForm(request.POST, instance=opportunity)
        if form.is_valid():
            form.save()
            messages.success(request, 'Sales opportunity updated successfully.')
            return redirect('opportunity_list')
    else:
        form = OpportunityForm(instance=opportunity)
    return render(request, 'crm/opportunity_form.html', {
        'form': form, 'action': 'Update', 'opportunity': opportunity
    })
