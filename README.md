# Research Colloquium Tabulation System

A specialized web-based tabulation system designed for the 9th Bicol ICT Research Colloquium. This system streamlines the evaluation process for academic research presentations and exhibits, replacing manual scoring with a digital, real-time solution.

## Key Features

### 1. Advanced Evaluation System
*   **Role-Based Access Control (RBAC)**: Secure pages for Administrators and Panelists.
*   **Dynamic Criteria**: Customizable scoring criteria with fixed points.
*   **Context-Aware Panel Interface**: Panelists only see and score teams assigned to their specific program/category.
*   **Offline Scoring Support**: Automatically saves scores locally if the internet connection is lost and syncs when restored.

### 2. Real-Time Analytics
*   **Live Scoreboard**: Automatically calculates and ranks teams in real-time.
*   **Program Filtering**: Instantly filter scoreboard results by specific academic programs (BSCS, BSIT, etc.).
*   **Auto-Refresh**: Scoreboard updates every 3 seconds without requiring page reloads (AJAX).

### 3. Administrative Tools
*   **Dashboard**: Centralized hub for managing Programs, Teams, Categories, Criteria, and Users.
*   **PDF Reports**: One-click generation of official "Final Results" documents with custom headers and signatory lines.
*   **Device Connectivity**: Built-in QR Code generator to easily connect mobile devices or tablets on the local network.
*   **Seed Data Script**: Quickly populate the database with test data for training or demos.

### 4. Modern User Interface
*   **Glassmorphism Design**: Modern, clean aesthetic with translucent cards and gradients.
*   **Responsive Layout**: Fully functional on desktops, tablets, and mobile phones.
*   **Toast Notifications**: Non-intrusive alerts for system actions (success/error messages).

## Technology Stack

*   **Backend**: Python, Flask, SQLAlchemy (SQLite)
*   **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
*   **PDF Generation**: FPDF
*   **Utilities**: Qrcode, Werkzeug Security

## Installation and Setup

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/mrfahrenheit0528/rc-exhibit-tabulation.git
    cd rc-exhibit-tabulation
    ```

2.  **Create a Virtual Environment**
    ```bash
    python -m venv venv
    ```

3.  **Activate Virtual Environment**
    *   Windows: `venv\Scripts\activate`
    *   Mac/Linux: `source venv/bin/activate`

4.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

5.  **Initialize Database**
    The system uses a local SQLite database. You can populate it with sample data using the seed script:
    ```bash
    python seed.py
    ```
    *This creates Admin (`admin`/`admin123`) and Panel accounts (`panel_bscs_1`/`panel123`, etc.).*

6.  **Run the Application**
    ```bash
    python main.py
    ```
    The application will start at `http://127.0.0.1:5000`.

## Usage Guide

### For Administrators
*   **Login**: Use the admin credentials.
*   **Connect Devices**: Go to the Dashboard and click "Connect Devices" to scan the QR code with mobile tablets.
*   **Manage Data**: Add/Edit Programs, Teams, and Criteria as needed.
*   **Monitor**: Use the "Live Scoreboard" to view rankings in real-time.
*   **Export**: Generate PDF reports for final documentation.

### For Panelists
*   **Login**: Use the assigned panel credentials.
*   **Score**: Navigate to the scoring page using the side panel or dashboard.
*   **Evaluate**: Use the sliders to rate each team. Scores save automatically.
*   **Submit**: Click "Submit" to finalize scores for a team.

## Folder Structure

*   `main.py`: Application entry point.
*   `website/`: Core application package.
    *   `__init__.py`: App factory and configuration.
    *   `models.py`: Database schema.
    *   `admin.py`: Administrator routes and logic.
    *   `panel.py`: Panelist routes and logic.
    *   `templates/`: HTML templates (organized by role).
    *   `static/`: CSS, JavaScript, and Images.
*   `instance/`: Contains the `database.db` file.

## Credits

Developed for the Junior Philippine Computer Society (JPCS) - Camarines Sur Polytechnic Colleges Chapter.
