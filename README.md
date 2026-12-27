# ApnaKirana — GitHub + Streamlit Prototype

An interactive demo of a neighbourhood Kirana commerce platform. It includes a customer ordering flow, a Kirana partner dashboard, inventory updates, order status management, scheduled delivery, returns, and an opt-in shared rider network.

> **Prototype only:** this project uses sample stores, products and session-based demo data. It does not connect to WhatsApp, a payment gateway, live inventory, maps, GPS, rider dispatch, or a production database.

## What is included

- `app.py` — Streamlit application with Customer and Kirana Partner experiences.
- `business_rules.py` — delivery-fee bands, order totals and Partner Kirana rider fee split. (A copy is also kept inside `apnakirana/` for package-based use.)
- `static/index.html` — the standalone browser prototype created earlier.
- `tests/test_business_rules.py` — tests for delivery fees, distance limits and order calculations.
- `requirements.txt` — Python dependencies.

## Business rules in this prototype

Maximum delivery radius: **3 km**.

| Distance | Partner Kirana rider | ApnaKirana rider |
|---|---:|---:|
| 0–1 km | ₹15 | ₹19 |
| 1–2 km | ₹20 | ₹29 |
| 2–3 km | ₹25 | ₹35 |

For Partner Kirana rider deliveries, the platform share is fixed at **₹5**. The remaining delivery fee goes to the store/rider pool; the Kirana store determines its own rider payout arrangement. ApnaKirana rider payout economics are not defined in this prototype.

## Run locally

Python 3.10 or newer is recommended.

```bash
git clone https://github.com/YOUR-USERNAME/apnakirana.git
cd apnakirana
python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

Install dependencies and start Streamlit:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## Test the business rules

```bash
pytest -q
```

## Publish to GitHub

1. Create a new empty GitHub repository named `apnakirana`.
2. Extract this project ZIP. The ZIP contents are already at the project root; `app.py`, `business_rules.py` and `requirements.txt` should sit beside each other.
3. Open a terminal in the extracted project folder.
4. Run:

```bash
git init
git add .
git commit -m "Initial ApnaKirana Streamlit prototype"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/apnakirana.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

## Deploy on Streamlit Community Cloud

1. Push this project to GitHub using the steps above.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/).
3. Choose **Create app** and select the `apnakirana` repository, `main` branch and `app.py` file.
4. Deploy. Streamlit installs packages from `requirements.txt`.

## Try the demo

- Use the sidebar to switch between **Customer** and **Kirana Partner**.
- In Customer, select a store, search products, add items, choose a delivery rider and place an order.
- Open **My orders & returns** to see placed orders. Mark the order delivered from the partner view before requesting a return.
- In Kirana Partner, accept/update order statuses, change inventory, opt the rider into the shared network, and inspect the demo settlement table.
- Use **Reset demo data** in the sidebar to restore the sample state.

## Important implementation notes

- Streamlit session state keeps demo data for the current browser session. Restarting or resetting the app clears the demo state.
- A real launch would need user authentication, persistent database storage, validated addresses and geocoding, real store catalogues, payment integration, WhatsApp Business integration, rider matching/dispatch, notifications, audit logs, and operational support processes.
- The HTML prototype is included at `static/index.html` and can be opened directly in a browser without Python.

### Important: keep the theme configuration when uploading to GitHub

Keep the hidden `.streamlit` folder at the repository root. It contains `config.toml`, which sets ApnaKirana's green-and-light theme. The app also enforces readable text and control colors through CSS, so the dashboard remains legible if a browser or Cloud theme preference differs. On GitHub, confirm that `.streamlit/config.toml` is present beside `app.py`.
