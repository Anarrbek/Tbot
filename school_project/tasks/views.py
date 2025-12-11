from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.contrib import messages
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Student, Task
from .serializers import StudentSerializer, TaskSerializer


def students_list(request):
    students = Student.objects.all()

    # allow staff users (teachers) to add students via the form
    if request.method == 'POST':
        if not request.user.is_authenticated or not request.user.is_staff:
            messages.error(request, 'Требуется вход как учитель для добавления студента.')
            return redirect('students')

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        if not username:
            messages.error(request, 'Имя пользователя обязательно.')
            return redirect('students')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Пользователь с таким именем уже существует.')
            return redirect('students')

        # create user and student
        user = User.objects.create_user(username=username, password=password or None)
        student = Student.objects.create(user=user)
        
        # handle photo upload if provided
        if 'photo' in request.FILES:
            student.photo = request.FILES['photo']
            student.save()
        
        messages.success(request, f'Студент "{username}" добавлен.')
        return redirect('students')

    return render(request, 'tasks/students.html', {'students': students})


@login_required
def create_task(request):
    if not request.user.is_staff:  # только учитель
        return redirect('/')

    if request.method == 'POST':
        title = request.POST['title']
        description = request.POST['description']

        Task.objects.create(
            title=title,
            description=description,
            created_by=request.user
        )

        return redirect('board')

    return render(request, 'tasks/create_task.html')


def board(request):
    tasks_create = Task.objects.filter(status='create')
    tasks_assigned = Task.objects.filter(status='assigned')
    tasks_done = Task.objects.filter(status='done')
    tasks_failed = Task.objects.filter(status='failed')
    students = Student.objects.all()

    context = {
        'create': tasks_create,
        'assigned': tasks_assigned,
        'done': tasks_done,
        'failed': tasks_failed,
        'students': students,
    }

    return render(request, 'tasks/board.html', context)


def task_detail(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    return render(request, 'tasks/task_detail.html', {'task': task})


@login_required
def task_done(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.status = 'done'
    task.save()
    return redirect('task_detail', task_id=task.id)


@login_required
def task_fail(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.status = 'failed'
    task.save()
    return redirect('task_detail', task_id=task.id)


@login_required
def update_task_ajax(request, task_id):
    """AJAX endpoint to update task status and assign to a student.

    Expects POST with 'status' and optional 'student_id'. Only staff (teachers)
    are allowed to assign/change tasks.
    Returns JSON with updated fields.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)

    task = get_object_or_404(Task, id=task_id)

    # allow staff (teachers) or the creator of the task to update it
    if not request.user.is_authenticated or not (request.user.is_staff or request.user == task.created_by):
        print(f"update_task_ajax: forbidden user={request.user} task={task.id} creator={task.created_by}")
        return JsonResponse({'error': 'forbidden'}, status=403)

    # Debug: print incoming POST data
    try:
        print('update_task_ajax: user=', request.user.username, 'POST=', dict(request.POST))
    except Exception:
        print('update_task_ajax: cannot print POST')

    status = request.POST.get('status')
    student_id = request.POST.get('student_id')

    if status:
        if status in dict(Task.STATUS_CHOICES):
            task.status = status
        else:
            return JsonResponse({'error': 'invalid status'}, status=400)

    if student_id:
        try:
            student = Student.objects.get(id=int(student_id))
            task.student = student
            # when assigning, set status to 'assigned' if not already
            task.status = 'assigned'
        except Student.DoesNotExist:
            return JsonResponse({'error': 'invalid student'}, status=400)

    task.save()

    return JsonResponse({
        'id': task.id,
        'status': task.status,
        'student_id': task.student.id if task.student else None,
    })


# REST API ViewSets
class StudentViewSet(viewsets.ModelViewSet):
    """API for managing students."""
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [IsAuthenticated]


class TaskViewSet(viewsets.ModelViewSet):
    """API for managing tasks."""
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # teachers see all tasks, students see only assigned to them
        user = self.request.user
        if user.is_staff:
            return Task.objects.all()
        try:
            student = Student.objects.get(user=user)
            return Task.objects.filter(student=student)
        except Student.DoesNotExist:
            return Task.objects.none()
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        """Assign task to a student."""
        task = self.get_object()
        student_id = request.data.get('student_id')
        
        if not student_id:
            return Response({'error': 'student_id required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            student = Student.objects.get(id=student_id)
            task.student = student
            task.status = 'assigned'
            task.save()
            return Response(TaskSerializer(task).data)
        except Student.DoesNotExist:
            return Response({'error': 'student not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['post'])
    def mark_done(self, request, pk=None):
        """Mark task as done."""
        task = self.get_object()
        task.status = 'done'
        task.save()
        return Response(TaskSerializer(task).data)
    
    @action(detail=True, methods=['post'])
    def mark_failed(self, request, pk=None):
        """Mark task as failed."""
        task = self.get_object()
        task.status = 'failed'
        task.save()
        return Response(TaskSerializer(task).data)
