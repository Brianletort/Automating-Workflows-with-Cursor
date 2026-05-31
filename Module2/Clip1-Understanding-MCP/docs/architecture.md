# Architecture

Source-of-truth architecture document for the WorkflowOps Demo App. The
filesystem MCP server in Module 2 exposes this file read-only to Cursor.

## Shape

```
HTTP request
     |
     v
app/routes/tasks.py     (only HTTP concerns)
     |
     v
app/services/tasks.py   (business logic)
     |
     v
app/store/memory.py     (in-memory store)
```

## Boundaries

- Routes never call the store directly. They depend on `TaskService`.
- Services never touch HTTP types.
- The store is the only stateful component. Tests swap it via
  `app.dependency_overrides[get_store]`.

## Why this layering matters

It is the same boundary the Cursor Agent should respect when it scopes
edits. If an edit crosses a layer (a route doing business logic, or a
service reaching into HTTP), the plan is wrong.
