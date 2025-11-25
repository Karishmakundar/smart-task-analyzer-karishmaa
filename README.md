# Smart Task Analyzer

A Django-based intelligent task management system that prioritizes your work using a weighted scoring algorithm.

## Setup Instructions

1.  **Prerequisites**: Python 3.8+ installed.
2.  **Clone the repository** (or navigate to the project directory).
3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Apply Migrations**:
    ```bash
    python manage.py migrate
    ```
5.  **Run the Server**:
    ```bash
    python manage.py runserver
    ```
6.  **Access the Application**: Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

## Algorithm Explanation

The core of the Smart Task Analyzer is the `score_tasks` function in `api/services.py`. It calculates a priority score for each task based on four key factors:

1.  **Urgency**: Calculated using a decay function `(1 / days_until_due)`. Tasks due sooner receive exponentially higher scores. Overdue tasks are capped at a maximum urgency score.
2.  **Importance**: A direct multiplier based on the user's 1-10 rating.
3.  **Effort**: Inversely proportional to estimated hours `(1 / estimated_hours)`. This rewards "quick wins" (low effort tasks).
4.  **Dependencies**: Tasks that block other tasks (i.e., are dependencies for others) receive a score boost. The algorithm counts how many tasks depend on a specific task to calculate this impact.

The system supports multiple **Strategies** by adjusting the weights of these factors:
*   **Smart Balance**: Balanced weights for a general-purpose score.
*   **Fastest Wins**: Heavily weights low effort.
*   **High Impact**: Heavily weights importance.
*   **Deadline Driven**: Heavily weights urgency.

## Design Decisions

*   **Hybrid Architecture**: The application uses Django templates for the initial page load but relies on vanilla JavaScript and a JSON API for all interactivity. This provides a "Single Page Application" feel without the complexity of a heavy frontend framework like React.
*   **Stateless Analysis vs. Stateful Suggestions**:
    *   The `/analyze` endpoint is designed to be stateless, accepting a list of tasks and returning them scored. This allows for flexible "what-if" scenarios and bulk imports without cluttering the database.
    *   The `/suggest` endpoint interacts with the persistent database to provide recommendations based on stored tasks.
*   **Service Layer**: The scoring logic is isolated in `api/services.py` rather than being embedded in models or views. This makes the code more testable and reusable.
*   **CSS Variables**: The frontend uses CSS variables for colors and fonts, making it easy to theming (e.g., dark mode) and maintaining consistency.

## Time Breakdown

*   **Backend Setup & Models**: ~30 mins
*   **Scoring Algorithm & Services**: ~45 mins
*   **API Implementation**: ~30 mins
*   **Frontend Development (HTML/CSS/JS)**: ~1 hour
*   **Testing & Verification**: ~30 mins
*   **Documentation**: ~15 mins

## Bonus Challenges Attempted

*   **Unit Tests**: Comprehensive tests for the scoring strategies and circular dependency detection are implemented in `api/tests.py`.

## Future Improvements

*   **User Authentication**: Allow multiple users to manage their own private task lists.
*   **Dependency Visualization**: A visual graph to show how tasks link together.
*   **Recurring Tasks**: Support for tasks that repeat on a schedule.
*   **Drag-and-Drop Ordering**: Allow users to manually override the algorithmic sorting.
