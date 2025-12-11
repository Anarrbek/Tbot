import os, sys, traceback
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'school_project.settings')
import django
django.setup()
from django.template.loader import render_to_string
from tasks.models import Task, Student

ctx = {
    'create': Task.objects.filter(status='create'),
    'assigned': Task.objects.filter(status='assigned'),
    'done': Task.objects.filter(status='done'),
    'failed': Task.objects.filter(status='failed'),
    'students': Student.objects.all(),
}

try:
    out = render_to_string('tasks/board.html', ctx)
    print('RENDERED LEN:', len(out))
    print(out[:2000])
except Exception as e:
    print('EXCEPTION:', type(e), e)
    traceback.print_exc()
    sys.exit(1)
