# Local Requirement Input — To-do list: Add Priority to Tasks

## Existing application
The repository contains a FastAPI + SQLite Task API that supports creating, listing, retrieving, completing and deleting tasks.

## Enhancement request
As a task owner, I want to assign a priority to each task so that I can distinguish urgent work from normal and low-priority work.

## Initial acceptance ideas (Requirements Agent must validate/refine)
- Supported priority values should be low, medium and high.
- New tasks should receive a sensible default when priority is omitted.
- A task's priority should be changeable after creation.
- Task read responses should include priority.
- Unsupported values should be rejected with a clear validation response.
- Updating an unknown task should return not found.
- Existing task data and CRUD behavior should remain compatible.

## Source
Local requirement for this project. The requirements agent confirms the default and the allowed values before treating them as approved.
