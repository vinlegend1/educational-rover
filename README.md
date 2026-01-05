# Educational Rover
An integrated platform for learning robotics and programming. This project features a **Python backend** for MAVLink-based hardware control and a **Blockly-powered web interface** for visual programming.

## 🛠️ Installation & Setup

### 1. Prerequisites
Before setting up the project, ensure the following are installed on your system:
* **Python 3.10+** (Python 3.14 initially used)
* **Node.js (LTS)** and **npm** (Node v22.20 & npm v10.9.3, specific versions prolly don't matter)

> [!TIP]
> **Windows Users:** For the best experience and to match the development environment, please use **WSL (Windows Subsystem for Linux)**. All steps below assume a Linux/WSL terminal environment.

### 2. Python Backend Setup
The backend handles the rover's logic and communication. We use a virtual environment to keep dependencies isolated.

1. **Navigate to the root directory:**
```bash
cd educational-rover
```

2. **Create and activate a Virtual Environment:**
```bash
python3 -m venv venv
source venv/bin/activate
```

3. **Install Dependencies:**
```bash
pip install -r requirements.txt
```

### 3. Web Frontend Setup

The frontend is a TypeScript application that provides the block-based coding workspace.

1. **Navigate to the web folder:**
```bash
cd web
```

2. **Install Node packages:**
```bash
npm install
```

3. **Build or Start the workspace:**
* To build the project: `npm run build`
* To start the dev server: `npm start`

---

## 📂 Project Structure

### 🐍 Python Backend (Sandbox & Server)

The root directory contains several standalone scripts used for prototyping features before they are integrated into the main server.

* **`server.py`**: The main engine. Hosts the API that connects the web interface to the rover hardware.
* **`movement.py`**: A sandbox script for testing motor commands and directional logic.
* **`fake_gps.py`**: Simulates MAVLink GPS coordinates for indoor testing.
* **`threaded.py`**: A prototype for handling concurrent tasks (e.g., sensor reading while moving).
* **`test_connection.py`**: A diagnostic tool to verify the link between the computer and the Flight Controller.
* **`help.py`**: A reference utility for looking up `pymavlink` method definitions and documentation.

### 🌐 Web Frontend (`/web`)

* **`src/blocks/`**: Definitions for custom visual blocks (Motors, Sensors, etc.).
* **`src/generators/`**: Logic that translates visual blocks into Python/JavaScript code.
* **`toolbox.ts`**: Configuration for the block categories in the sidebar.
* **`index.ts`**: The main entry point for the web application.

---

## 📦 Requirements Management

If you add new Python libraries, remember to update the requirements file while your virtual environment is active:

```bash
pip freeze > requirements.txt
```

