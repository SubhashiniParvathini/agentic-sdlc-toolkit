# Playwright source

`leave.spec.ts` is the automation source for the leave tracker API. It is not run as part of implementation. The suite that runs now is `python -m pytest -q projects/leave-tracker/app/tests`.

Set `LEAVE_BASE_URL` when the page is running. The default is `http://127.0.0.1:8001`.
