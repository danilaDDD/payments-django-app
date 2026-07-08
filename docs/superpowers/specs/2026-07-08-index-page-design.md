# Index page design

## Purpose

Add a home page reachable at `/`, as a placeholder for the future ДДС records
table (dashboard requirement from the task spec). No ДДС models exist yet, so
this page is intentionally minimal: a greeting and a note that the records
table is coming later.

## Scope

In scope:
- New `index` Django app.
- `IndexView` serving a simple greeting page at `/`, login required.
- Sidebar link to the home page.
- Login now redirects to the home page instead of the admin index.

Out of scope (future work):
- ДДС record model (status, type, category, subcategory, amount, comment).
- The records table and its filters (date range, status, type, category,
  subcategory).
- Reference-data management pages (statuses, types, categories,
  subcategories).

## Architecture

- New app `index`, added to `INSTALLED_APPS` in `payments/settings.py`,
  following the same structure as the existing `account` app:
  - `index/views.py`
  - `index/urls.py` (`app_name = 'index'`)
  - `templates/index/home.html`
- `IndexView(LoginRequiredMixin, BaseView, TemplateView)`
  - `template_name = 'index/home.html'`
  - Anonymous visitors are redirected to `account:login` via the existing
    `LOGIN_URL` setting (with `?next=` pointing back to `/`).
- `payments/urls.py` adds `path('', include('index.urls'))` alongside the
  existing `path('', include('account.urls'))`. `index.urls` owns the empty
  path (`''`); `account.urls` owns `register/`, `login/`, `logout/` — no
  collision.

## Content

`templates/index/home.html` extends `base.html` and reuses the same Bootstrap
card layout as the login/register pages (centered card, `shadow-lg
border-0`). It shows:
- A greeting using the user's display name (`request.user.get_full_name`,
  falling back to `request.user.username` if blank).
- A short note that the ДДС records table is coming soon.

## Navigation tie-ins

- `common/views.py` (`BaseView.get_sidebar_items`) gains a "Главная" entry
  pointing to `index:home`, shown alongside "Админ-панель" for authenticated
  users (both entries are only shown when the user is authenticated, per the
  existing branching logic).
- `LOGIN_REDIRECT_URL` in `payments/settings.py` changes from `'admin:index'`
  to `'index:home'`, since the app now has its own home page to land users on
  after login.

## Testing

Manual verification once the environment has Django installed:
- Visiting `/` while logged out redirects to `/login/?next=/`.
- Logging in redirects to `/` and shows the greeting with the user's name.
- Sidebar shows "Главная" linking to `/`.