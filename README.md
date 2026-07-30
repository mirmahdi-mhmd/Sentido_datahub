# Sentido Datahub

A desktop data management application built with **PySide6** and a **SQL Server** backend, following an **MVC (Model-View-Controller)** architecture. Built as a portfolio/learning project to explore desktop app development, relational database design, and SQL Server authentication.

## Features

Manage data across the following areas, each with its own page, table view, search, and full CRUD (create, edit, remove):

- **Product** — finished products
- **Electronic Component (EC)** — type, part number, marking, footprint, manufacturer
- **PCB** — boards, sheet quantities, thickness, color, finishing
- **LOM** (Line of Materials) — links PCBs to electronic components with feeder/nozzle/count data
- **Mechanical component** — mechanical parts inventory
- **Serial** — serial numbers and MAC addresses tied to products
- **Customer** — customer contact details
- **Order** — orders and order line items, tied to customers, products, and serials

Plus a dedicated **Admin Panel** for managing application users (create, edit, remove, reset password), separate from the regular login flow.

## Architecture

```
View/         - PySide6 UI (QDialog/QMainWindow pages, dialogs, reusable widgets)
Model/        - Data access layer (pyodbc queries against SQL Server)
Controller/   - Wires View signals to Model methods, holds app state
main.py       - Entry point
Queries.sql   - Full database schema (tables + roles)
```

Each data page (e.g. `Customer_Page`) follows the same pattern:
- A `*PageView` (table + toolbar + searchbar)
- A set of dialogs under `*_Dialogs/` for insert/edit/remove/search
- A `*PageModel` handling the actual SQL
- A `*PageController` connecting the two, plus one sub-controller per dialog

## Authentication & Security Model

This app deliberately avoids storing any password in its own database. Instead:

- Every person (regular user or admin) is a **real SQL Server login** (`CREATE LOGIN`), not a row with a password column.
- Logging in means the app attempts to open a live SQL Server connection using the exact username/password the person typed. If it connects, they're authenticated — SQL Server itself is the source of truth for "is this the right password."
- `tbl_User` and `tbl_Admin` store only profile data (Name, Tel, Gmail) — never passwords.
- Two **database roles** control what each type of login can touch:
  - `app_user_role` — full access to all data tables, explicitly **denied** access to `tbl_User`/`tbl_Admin`
  - `app_admin_role` — full access to everything, including user/admin management
- There is no self-service "forgot password" flow with emailed codes. That flow was deliberately removed: a desktop client has no secure way to generate and send a one-time code without briefly holding it in its own process memory. Password resets are instead an **admin-only** action from the Admin Panel.
- Because of this, there is an inherent "who resets the last admin" limit — if every admin account is locked out, recovery requires direct SQL Server access (e.g. the `sa` account), the same way this is handled at any organization. This isn't a gap in the app; it's a fundamental property of any system with a root of trust.

## Requirements

- Python 3.x
- [PySide6](https://pypi.org/project/PySide6/)
- [pyodbc](https://pypi.org/project/pyodbc/)
- SQL Server (Developer or Express edition is fine for local/internal use)
- **ODBC Driver 17 (or later) for SQL Server** — separate download from SQL Server itself

```bash
pip install PySide6 pyodbc
```

## Database Setup

1. Install SQL Server and enable **TCP/IP** (SQL Server Configuration Manager → Network Configuration), matching the port used in `Model/Connection.py` (default `1433`).
2. Enable **Mixed Mode Authentication** (SSMS → right-click server → Properties → Security → "SQL Server and Windows Authentication mode"), then restart the SQL Server service. This is required — regular/admin logins are SQL Server logins, not Windows accounts.
3. Run `Queries.sql` in SSMS to create the database, all tables, and the two database roles.
4. Create at least one admin login so you can access the Admin Panel and start adding other users from there:
   ```sql
   USE master;
   CREATE LOGIN YourAdminName WITH PASSWORD = 'YourPassword1!', CHECK_POLICY = OFF, DEFAULT_DATABASE = Sentido_datahub;

   USE Sentido_datahub;
   CREATE USER YourAdminName FOR LOGIN YourAdminName;
   ALTER ROLE app_admin_role ADD MEMBER YourAdminName;
   ```
5. Update `Model/Connection.py` with your server name/instance and port if different from the defaults.

## Running the app

```bash
python main.py
```

Log in with the SQL Server login/password created above. Regular users are created and managed from the Admin Panel by an existing admin.

## Notes

- Password rule (enforced in the app before any SQL Server login is created): minimum 8 characters, at least 3 of {uppercase, lowercase, digit, symbol}.
- Username rule: 8–12 characters, must start with a letter, letters/digits/underscore only.
- `CHECK_POLICY` is turned off for created logins — the app's own validation is the single source of truth for password rules, rather than relying on the host machine's Windows password policy (which varies by machine and isn't guaranteed to match).
