from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Count, Q
from django.core.paginator import Paginator
from .forms import TeacherForm
from .models import Teacher, next_teacher_id


def teacher_dashboard(request):
    """Render the Teacher Management System dashboard."""
    total_teachers = Teacher.objects.count()
    department_counts = list(
        Teacher.objects.values('department')
        .annotate(total=Count('id'))
        .order_by('-total', 'department')
    )
    for item in department_counts:
        item['pct'] = round((item['total'] / total_teachers) * 100) if total_teachers else 0

    return render(request, 'teachers/teacher_dashboard.html', {
        'total_teachers': total_teachers,
        'total_departments': len(department_counts),
        'next_id': next_teacher_id(),
        'department_counts': department_counts[:6],
        'recent_teachers': Teacher.objects.order_by('-id')[:5],
    })


def teacher_create(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('teacher_list')
    else:
        form = TeacherForm()

    return render(request, 'teachers/teacher_form.html', {
        'form': form,
        'next_teacher_id': next_teacher_id(),
        'title': 'Add Teacher',
    })


def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            return redirect('teacher_list')
    else:
        form = TeacherForm(instance=teacher)

    return render(request, 'teachers/teacher_form.html', {
        'form': form,
        'next_teacher_id': teacher.teacher_id,
        'title': 'Update Teacher',
    })


def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        teacher.delete()
        return redirect('teacher_list')
    return render(request, 'teachers/teacher_confirm_delete.html', {'teacher': teacher})


def teacher_list(request):
    teachers = Teacher.objects.all()
    search_query = request.GET.get('q', '').strip()
    department_filter = request.GET.get('department', '').strip()

    if search_query:
        teachers = teachers.filter(
            Q(teacher_id__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(department__icontains=search_query)
            | Q(contact_number__icontains=search_query)
        )
    if department_filter:
        teachers = teachers.filter(department=department_filter)

    departments = Teacher.objects.order_by('department').values_list('department', flat=True).distinct()
    result_count = teachers.count()
    teachers = Paginator(teachers, 10).get_page(request.GET.get('page'))
    return render(request, 'teachers/teacher_list.html', {
        'teachers': teachers,
        'search_query': search_query,
        'department_filter': department_filter,
        'departments': departments,
        'total_teachers': Teacher.objects.count(),
        'total_departments': departments.count(),
        'result_count': result_count,
    })
