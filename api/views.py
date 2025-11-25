from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
import json
from .services import score_tasks
from .models import Task

def home(request):
    return render(request, 'index.html')

@csrf_exempt
def analyze_tasks(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            # Expecting a list of tasks
            if not isinstance(data, list):
                 # Maybe it's { "tasks": [...] }?
                 if isinstance(data, dict) and 'tasks' in data:
                     data = data['tasks']
                 else:
                     return JsonResponse({'error': 'Expected a list of tasks'}, status=400)
            
            # Check for strategy param
            strategy = request.GET.get('strategy', 'smart_balance')
            
            # Ensure tasks have IDs for dependency resolution
            # If not, we can't really resolve dependencies, but we can still score other factors.
            # We'll assume valid input for now.
            
            scored = score_tasks(data, strategy)
            return JsonResponse(scored, safe=False)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def suggest_tasks(request):
    # Fetch all tasks from DB
    tasks = Task.objects.all()
    # Convert to dicts
    task_list = []
    for t in tasks:
        # Resolve dependencies (ids)
        dep_ids = list(t.dependencies.values_list('id', flat=True))
        task_list.append({
            'id': t.id,
            'title': t.title,
            'due_date': t.due_date.strftime('%Y-%m-%d'),
            'estimated_hours': t.estimated_hours,
            'importance': t.importance,
            'dependencies': dep_ids
        })
    
    scored = score_tasks(task_list, strategy='smart_balance')
    # Return top 3
    return JsonResponse({'suggestions': scored[:3]})

@csrf_exempt
def create_task(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            t = Task.objects.create(
                title=data['title'],
                due_date=data['due_date'],
                estimated_hours=data['estimated_hours'],
                importance=data['importance']
            )
            if 'dependencies' in data:
                t.dependencies.set(data['dependencies'])
            return JsonResponse({'id': t.id, 'message': 'Task created'}, status=201)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Method not allowed'}, status=405)
