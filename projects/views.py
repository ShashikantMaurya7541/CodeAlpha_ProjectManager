from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AddMemberForm, CommentForm, ProjectForm, TaskForm
from .models import Project, Task


def register(request):
    if request.user.is_authenticated:
        return redirect('project_list')
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('project_list')
    return render(request, 'registration/register.html', {'form': form})


@login_required
def project_list(request):
    projects = Project.objects.filter(members=request.user)
    return render(request, 'projects/project_list.html', {'projects': projects})


@login_required
def project_create(request):
    form = ProjectForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.members.add(request.user)
        messages.success(request, 'Project created.')
        return redirect('project_detail', pk=project.pk)
    return render(request, 'projects/form.html', {'form': form, 'title': 'New Project'})


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk, members=request.user)
    columns = []
    for value, label in Task.STATUS_CHOICES:
        columns.append({
            'label': label,
            'tasks': project.tasks.filter(status=value).select_related('assigned_to'),
        })
    context = {
        'project': project,
        'columns': columns,
        'statuses': Task.STATUS_CHOICES,
        'is_owner': project.owner == request.user,
        'member_form': AddMemberForm(),
    }
    return render(request, 'projects/project_detail.html', context)


@login_required
@require_POST
def add_member(request, pk):
    project = get_object_or_404(Project, pk=pk, members=request.user)
    if project.owner != request.user:
        messages.error(request, 'Only the project owner can add members.')
        return redirect('project_detail', pk=pk)
    form = AddMemberForm(request.POST)
    if form.is_valid():
        username = form.cleaned_data['username'].strip()
        User = get_user_model()
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.error(request, f'No user named "{username}". Ask them to register first.')
        else:
            project.members.add(user)
            messages.success(request, f'{user.username} added to the project.')
    return redirect('project_detail', pk=pk)


@login_required
def task_create(request, pk):
    project = get_object_or_404(Project, pk=pk, members=request.user)
    form = TaskForm(request.POST or None, project=project)
    if request.method == 'POST' and form.is_valid():
        task = form.save(commit=False)
        task.project = project
        task.created_by = request.user
        task.save()
        messages.success(request, 'Task created.')
        return redirect('project_detail', pk=project.pk)
    return render(request, 'projects/form.html', {
        'form': form, 'title': f'New Task in {project.name}', 'back': project,
    })


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk, project__members=request.user)
    comment_form = CommentForm(request.POST or None)
    if request.method == 'POST' and comment_form.is_valid():
        comment = comment_form.save(commit=False)
        comment.task = task
        comment.author = request.user
        comment.save()
        return redirect('task_detail', pk=task.pk)
    return render(request, 'projects/task_detail.html', {
        'task': task,
        'comments': task.comments.select_related('author'),
        'comment_form': comment_form,
        'statuses': Task.STATUS_CHOICES,
        'can_delete': request.user in (task.created_by, task.project.owner),
    })


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, project__members=request.user)
    form = TaskForm(request.POST or None, instance=task, project=task.project)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Task updated.')
        return redirect('task_detail', pk=task.pk)
    return render(request, 'projects/form.html', {
        'form': form, 'title': 'Edit Task', 'back': task.project,
    })


@login_required
@require_POST
def task_status(request, pk):
    task = get_object_or_404(Task, pk=pk, project__members=request.user)
    new_status = request.POST.get('status')
    if new_status in dict(Task.STATUS_CHOICES):
        task.status = new_status
        task.save(update_fields=['status'])
    if request.POST.get('next') == 'detail':
        return redirect('task_detail', pk=task.pk)
    return redirect('project_detail', pk=task.project.pk)


@login_required
@require_POST
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, project__members=request.user)
    if request.user not in (task.created_by, task.project.owner):
        messages.error(request, 'Only the task creator or project owner can delete this task.')
        return redirect('task_detail', pk=task.pk)
    project_pk = task.project.pk
    task.delete()
    messages.success(request, 'Task deleted.')
    return redirect('project_detail', pk=project_pk)
