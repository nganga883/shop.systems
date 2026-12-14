# Shop Item System

A small local web app for managing shop stock and recording sales.

## Features

- Add, search, edit, sell, and restock products.
- Record each sale with its quantity, sale price, and payment method.
- Review sales and profit for a day or month, with an optional payment filter.
- View sold products and use the suggested quantity to restock.

## Run locally

1. Install Python 3 if it is not already installed.
2. Open PowerShell in this project folder.
3. Create a virtual environment and install Flask:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Start the web app:

   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```

5. Open <http://127.0.0.1:5000> in your browser.

Keep the PowerShell window open while using the site. Press Ctrl+C in that
window to stop the server. If `py` is not recognized, replace it with the path
to your Python executable when creating `.venv`.

## Start automatically when you sign in to Windows

The `start_stockroom.ps1` launcher runs the app with the project's virtual
environment and writes startup output to `%LOCALAPPDATA%\Stockroom\app.log`.
It is intended to be run by a Windows Task Scheduler task at sign-in. The site
will be available at <http://127.0.0.1:5000> while this computer is awake. It
will not be reachable while the computer is shut down or asleep.
