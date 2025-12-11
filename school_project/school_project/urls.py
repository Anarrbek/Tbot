from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from tasks import views

router = DefaultRouter()
router.register(r'students', views.StudentViewSet)
router.register(r'tasks', views.TaskViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),

    # журнал студентов
    path('', views.students_list, name='students'),

    # создание задания (только учитель)
    path('create/', views.create_task, name='create_task'),

    # канбан-доска
    path('board/', views.board, name='board'),

    # подробности задания
    path('task/<int:task_id>/', views.task_detail, name='task_detail'),

    # статус: выполнено / не выполнено
    path('task/<int:task_id>/done/', views.task_done, name='task_done'),
    path('task/<int:task_id>/fail/', views.task_fail, name='task_fail'),
    path('task/<int:task_id>/update/', views.update_task_ajax, name='task_update'),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

