# NEXCART — Premium Storefront Upgrade

A Django e-commerce internship project with a polished, responsive storefront.

## What's included
- Premium NEXCART storefront with a dark editorial hero, responsive navigation, benefit strip and refined product cards
- Product search by product name or description
- Product detail pages with availability and add-to-bag actions
- Shopping cart with quantity badge, item removal and order summary
- Registration, login, checkout and order history screens
- Django admin for managing products and orders
- SQLite configured by default for simple local development
- Existing product, cart, stock and order workflows retained

## Windows setup (PowerShell)

1. Open this folder in VS Code.
2. Create and activate a virtual environment if you do not already have one:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

4. Apply migrations and start the server:

```powershell
python manage.py migrate
python manage.py runserver
```

5. Open the store and admin:
- Store: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## Updating an existing NEXCART installation

This source package does **not** include `db.sqlite3` or the `venv` folder. When copying these files into an existing project folder, keep your existing `db.sqlite3` and `venv` folder. The database file contains your local products and orders.

## Important notes
- Checkout is a demo flow. It saves orders but does not collect online payments.
- SQLite is used for local development to avoid native MySQL driver issues on Windows. MySQL can be configured later if required.
- `DEBUG=True` and the development secret key are for local learning only. Do not deploy this configuration publicly.
- Before deployment, configure environment variables, production security settings, HTTPS and static-file hosting.
- Do not publish database files, passwords, secret keys or customer details to GitHub.
