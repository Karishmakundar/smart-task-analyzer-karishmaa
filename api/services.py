from datetime import date, datetime

def calculate_days_until_due(due_date_str):
    try:
        due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
        delta = (due_date - date.today()).days
        return delta
    except (ValueError, TypeError):
        return None

def detect_circular_dependencies(tasks):
    """
    Detects circular dependencies in a list of tasks.
    Returns a set of task IDs that are part of a cycle.
    """
    adj = {task['id']: task.get('dependencies', []) for task in tasks}
    visited = set()
    recursion_stack = set()
    cycles = set()

    def dfs(node):
        visited.add(node)
        recursion_stack.add(node)
        
        for neighbor in adj.get(node, []):
            if neighbor not in visited:
                if dfs(neighbor):
                    return True
            elif neighbor in recursion_stack:
                cycles.add(node)
                return True
        
        recursion_stack.remove(node)
        return False

    for task in tasks:
        if task['id'] not in visited:
            dfs(task['id'])
            
    return cycles

def calculate_dependency_impact(task_id, tasks):
    """
    Calculates how many tasks depend on this task (direct and indirect?).
    For simplicity, let's count direct dependents first, or build a full graph.
    "Tasks that block other tasks should rank higher".
    """
    # Build reverse graph: who depends on whom
    # task['dependencies'] lists what the task depends ON (prerequisites).
    # So if A depends on B, B blocks A. B should rank higher.
    # We need to count how many tasks have 'task_id' in their dependencies.
    count = 0
    for t in tasks:
        if task_id in t.get('dependencies', []):
            count += 1
    return count

def score_tasks(tasks, strategy='smart_balance'):
    """
    Scores and sorts a list of tasks based on the strategy.
    """
    # Define weights based on strategy
    weights = {
        'smart_balance': {'urgency': 10, 'importance': 5, 'effort': 5, 'dependency': 5},
        'fastest_wins': {'urgency': 2, 'importance': 2, 'effort': 20, 'dependency': 2},
        'high_impact': {'urgency': 2, 'importance': 20, 'effort': 2, 'dependency': 2},
        'deadline_driven': {'urgency': 20, 'importance': 2, 'effort': 2, 'dependency': 2},
    }
    
    w = weights.get(strategy, weights['smart_balance'])
    
    scored_tasks = []
    
    # Pre-calculate dependency impact (number of tasks blocked by this one)
    dependency_counts = {task['id']: calculate_dependency_impact(task['id'], tasks) for task in tasks}
    
    for task in tasks:
        # 1. Urgency
        days_until = calculate_days_until_due(task.get('due_date'))
        if days_until is None:
            urgency_score = 0
        elif days_until < 0:
            urgency_score = 100 # Overdue is critical
        elif days_until == 0:
            urgency_score = 50 # Due today
        else:
            # Decay function: 1/days. 
            # Example: 1 day -> 1.0, 10 days -> 0.1
            urgency_score = (1 / days_until) * 50
            
        # 2. Importance (1-10)
        importance_score = task.get('importance', 0)
        
        # 3. Effort (Estimated hours)
        # Lower effort -> Higher score (for "Fastest Wins")
        hours = task.get('estimated_hours', 1)
        if hours <= 0: hours = 0.5 # Avoid division by zero
        effort_score = (1 / hours) * 10
        
        # 4. Dependencies
        # If I block 5 tasks, I am important.
        dep_score = dependency_counts.get(task['id'], 0) * 5
        
        # Total Score
        total_score = (
            (urgency_score * w['urgency']) +
            (importance_score * w['importance']) +
            (effort_score * w['effort']) +
            (dep_score * w['dependency'])
        )
        
        task_copy = task.copy()
        task_copy['score'] = round(total_score, 2)
        task_copy['breakdown'] = {
            'urgency': round(urgency_score * w['urgency'], 2),
            'importance': round(importance_score * w['importance'], 2),
            'effort': round(effort_score * w['effort'], 2),
            'dependency': round(dep_score * w['dependency'], 2)
        }
        scored_tasks.append(task_copy)
        
    # Sort by score descending
    scored_tasks.sort(key=lambda x: x['score'], reverse=True)
    return scored_tasks
