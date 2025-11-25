let tasks = [];

document.addEventListener('DOMContentLoaded', () => {
    // Tabs
    const tabs = document.querySelectorAll('.tab-btn');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById(`${tab.dataset.tab}-tab`).classList.add('active');
        });
    });

    // Single Task Form
    document.getElementById('single-task-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const title = document.getElementById('title').value;
        const dueDate = document.getElementById('due_date').value;
        const hours = parseFloat(document.getElementById('hours').value);
        const importance = parseInt(document.getElementById('importance').value);
        const depStr = document.getElementById('dependencies').value;
        const dependencies = depStr ? depStr.split(',').map(s => parseInt(s.trim())).filter(n => !isNaN(n)) : [];

        const task = {
            id: Date.now(), // Temp ID
            title,
            due_date: dueDate,
            estimated_hours: hours,
            importance,
            dependencies
        };

        // Add to local list
        tasks.push(task);
        renderTasks(tasks);
        
        // Save to DB (Background)
        try {
            await fetch('/api/tasks/', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(task)
            });
            // Refresh suggestions after adding
            loadSuggestions();
        } catch (err) {
            console.error('Failed to save to DB', err);
        }

        e.target.reset();
        document.querySelector('output').textContent = '5';
    });

    // Load JSON
    document.getElementById('load-json-btn').addEventListener('click', () => {
        const input = document.getElementById('json-input').value;
        try {
            const jsonTasks = JSON.parse(input);
            if (Array.isArray(jsonTasks)) {
                tasks = [...tasks, ...jsonTasks];
                renderTasks(tasks);
                alert('Tasks loaded!');
            } else {
                alert('Invalid JSON: Must be an array');
            }
        } catch (e) {
            alert('Invalid JSON');
        }
    });

    // Analyze
    document.getElementById('analyze-btn').addEventListener('click', async () => {
        const strategy = document.getElementById('strategy').value;
        const res = await fetch(`/api/tasks/analyze/?strategy=${strategy}`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(tasks)
        });
        const scoredTasks = await res.json();
        renderTasks(scoredTasks, true);
    });

    // Suggest
    document.getElementById('suggest-btn').addEventListener('click', loadSuggestions);
    
    // Initial load
    loadSuggestions();
});

async function loadSuggestions() {
    try {
        const res = await fetch('/api/tasks/suggest/');
        const data = await res.json();
        const list = document.getElementById('suggestion-list');
        list.innerHTML = '';
        if (data.suggestions && data.suggestions.length > 0) {
            data.suggestions.forEach(task => {
                list.appendChild(createTaskCard(task, true));
            });
        } else {
            list.innerHTML = '<div class="empty-state">No suggestions for today.</div>';
        }
    } catch (e) {
        console.error("Failed to load suggestions", e);
    }
}

function renderTasks(taskList, isScored = false) {
    const container = document.getElementById('task-list');
    container.innerHTML = '';
    if (taskList.length === 0) {
        container.innerHTML = '<div class="empty-state">Add tasks to see analysis.</div>';
        return;
    }
    taskList.forEach(task => {
        container.appendChild(createTaskCard(task, isScored));
    });
}

function createTaskCard(task, isScored) {
    const div = document.createElement('div');
    div.className = 'task-card';
    
    let scoreHtml = '';
    if (isScored && task.score !== undefined) {
        let badgeClass = 'score-low';
        if (task.score > 70) badgeClass = 'score-high';
        else if (task.score > 40) badgeClass = 'score-medium';
        
        scoreHtml = `
            <div class="task-score">
                <div class="score-badge ${badgeClass}">Score: ${task.score}</div>
                <div class="score-details">
                    Urg: ${task.breakdown?.urgency || 0} | Imp: ${task.breakdown?.importance || 0}
                </div>
            </div>
        `;
    }

    div.innerHTML = `
        <div class="task-info">
            <h3>${task.title}</h3>
            <div class="task-meta">
                <span>Due: ${task.due_date}</span>
                <span>${task.estimated_hours}h</span>
                <span>Imp: ${task.importance}</span>
            </div>
        </div>
        ${scoreHtml}
    `;
    return div;
}
