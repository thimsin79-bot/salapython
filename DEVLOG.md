# Dev Log

Running notes of what was done and what to do next. Newest entry on top.

---

## 2026-12-02

### Done today
- Added 10 more students to the hardcoded `STUDENTS` list (13 total) in `students/views.py`.
- Built a styled **student list table** (`students/templates/students/student_list.html`): `#`, Student (avatar + link), Class, Score tiers.
- Added columns **Gender, Subject, Average, Rank, Mention**.
  - Rank computed by average (desc); Mention grade: Excellent ≥90, Very Good ≥80, Good ≥70, Fair ≥60, Pass ≥50, else Fail.
- Added **pagination** (5 per page) via Django `Paginator`; page links keep the search query.
- Added **search box** (filters name / class / subject / gender / mention) and an **+ Add New Student** button.
- Applied a **light, modern theme** across list, detail, add, edit and delete pages (soft slate bg, white cards, indigo/violet accents, pastel badges).
- Implemented full **CRUD**:
  - Create: `GET/POST /students/add/` (shared `student_form.html`)
  - Read: `/students/` and `/students/<id>/`
  - Update: `GET/POST /students/<id>/edit/`
  - Delete: `GET/POST /students/<id>/delete/` (confirmation page)
  - Rank/mention recompute after create/edit/delete; table rows + detail page have View/Edit/Delete actions.
- Made the list **responsive**: table collapses into stacked cards ≤820px; toolbar stacks ≤640px; forms reflow.
- Verified all pages render and serve `200`; isolated create→edit→delete cycle passes.

### Next time
- [ ] Move data from the in-memory `STUDENTS` list to **Django models + database** for real persistence (SQLite or Neon Postgres).
- [ ] Replace manual POST parsing with **Django Forms** (validation, error display).
- [ ] Add authentication + permissions so only staff can edit/delete.
- [ ] Add sorting (by name/score/average) and extra filters (class, gender).
- [ ] Show flash/messages after create, update and delete.
- [ ] Add automated tests for views (CRUD, search, pagination).
- [ ] Optionally link `DEVLOG.md` from `README.md`.

### Notes / gotchas
- Data is still **in-memory**, so any add/edit/delete is lost when the dev server restarts.
- Run the server with: `.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000` (only `.venv` has Django installed).
- Start dev server with `DJANGO_DEBUG=true` so template edits hot-reload.
