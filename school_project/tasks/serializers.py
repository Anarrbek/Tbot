from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Student, Task


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']


class StudentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Student
        fields = ['id', 'user']


class TaskSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    student = StudentSerializer(read_only=True)
    student_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    status_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status', 'status_display', 'student', 'student_id', 'created_by']
        read_only_fields = ['id', 'created_by']
    
    def get_status_display(self, obj):
        return obj.get_status_display()
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        student_id = validated_data.pop('student_id', None)
        task = Task.objects.create(**validated_data)
        if student_id:
            try:
                task.student = Student.objects.get(id=student_id)
                task.save()
            except Student.DoesNotExist:
                pass
        return task
    
    def update(self, instance, validated_data):
        student_id = validated_data.pop('student_id', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if student_id is not None:
            try:
                instance.student = Student.objects.get(id=student_id)
            except Student.DoesNotExist:
                instance.student = None
        instance.save()
        return instance
