@echo off
setlocal EnableDelayedExpansion

echo.
echo ========================================================
echo   RecApp Premium v2.0.0 - Insurance Document Analyzer
echo   Powered by GPT-5-mini with 190k Context Window  
echo ========================================================
echo.

echo [DEBUG] Starting batch script execution
echo [DEBUG] Current directory: %CD%
echo [DEBUG] Current time: %TIME%
echo.

echo [STEP 1] Checking Python installation...
echo [DEBUG] About to run: C:\Python313\python.exe --version

REM Use specific Python 3.13 to avoid pyenv conflicts
C:\Python313\python.exe --version >nul 2>&1 && (
    echo [DEBUG] Python 3.13 command succeeded
    C:\Python313\python.exe --version
    echo [SUCCESS] Python 3.13 found and working
    set PYTHON_CMD=C:\Python313\python.exe
) || (
    echo [WARNING] Python 3.13 not found, trying system python
    python --version >nul 2>&1 && (
        echo [DEBUG] System python command succeeded
        python --version
        echo [SUCCESS] System Python found and working
        set PYTHON_CMD=python
    ) || (
        echo [ERROR] No Python found
        pause
        exit /b 1
    )
)

echo [DEBUG] Using Python: !PYTHON_CMD!
echo [DEBUG] Moving to step 2...
echo.

echo [STEP 2] Checking virtual environment...
echo [DEBUG] Looking for venv directory
if exist "venv\" (
    echo [INFO] Virtual environment directory exists
    echo [DEBUG] venv directory found at: %CD%\venv
) else (
    echo [SETUP] No virtual environment found, creating one...
    echo [DEBUG] About to run: !PYTHON_CMD! -m venv venv
    !PYTHON_CMD! -m venv venv && (
        echo [SUCCESS] Virtual environment created
    ) || (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
)

echo [DEBUG] Moving to step 3...
echo.

echo [STEP 3] Activating virtual environment...
echo [DEBUG] Looking for activation script at: %CD%\venv\Scripts\activate.bat
if not exist "venv\Scripts\activate.bat" (
    echo [WARNING] Windows activation script not found
    echo [INFO] This venv appears to be created for Linux/WSL or wrong Python version
    echo [FIX] Recreating virtual environment for Windows with Python 3.13...
    echo [DEBUG] Removing incompatible venv directory
    rmdir /s /q venv
    echo [DEBUG] Creating new Windows-compatible venv
    !PYTHON_CMD! -m venv venv && (
        echo [SUCCESS] New virtual environment created for Windows
    ) || (
        echo [ERROR] Failed to recreate virtual environment
        pause
        exit /b 1
    )
)

echo [DEBUG] About to activate virtual environment
call venv\Scripts\activate.bat
echo [DEBUG] Activation completed
echo [SUCCESS] Virtual environment activated

echo [DEBUG] Moving to step 4...
echo.

echo [STEP 4] Checking and installing packages...
echo [DEBUG] Checking if requirements.txt exists
if not exist "requirements.txt" (
    echo [ERROR] requirements.txt not found
    pause
    exit /b 1
)

echo [DEBUG] About to check if FastAPI is installed
pip show fastapi >nul 2>&1 && (
    echo [INFO] Packages already installed
    echo [DEBUG] FastAPI already present, skipping installation
) || (
    echo [INSTALL] Installing packages - this may take several minutes...
    echo [DEBUG] First upgrading pip to latest version
    python -m pip install --upgrade pip
    
    echo [DEBUG] Attempting installation with compatible versions
    if exist "requirements_compatible.txt" (
        echo [INFO] Using Python 3.13 compatible package versions
        pip install -r requirements_compatible.txt && (
            echo [SUCCESS] Compatible packages installed
        ) || (
            echo [WARNING] Compatible installation failed, trying original requirements
            echo [DEBUG] Installing core packages individually
            pip install fastapi uvicorn[standard] python-dotenv openai pydantic python-multipart pypdf python-docx psutil
            echo [WARNING] Installing sentence-transformers and chromadb separately
            pip install sentence-transformers chromadb --no-deps --force-reinstall || echo [WARNING] ML packages may have issues, continuing...
            echo [INFO] Core installation completed, some ML features may be limited
        )
    ) else (
        echo [DEBUG] About to run: pip install -r requirements.txt
        pip install -r requirements.txt && (
            echo [SUCCESS] Packages installed
        ) || (
            echo [WARNING] Full installation failed, installing core packages only
            pip install fastapi uvicorn[standard] python-dotenv openai pydantic python-multipart pypdf python-docx psutil
            echo [INFO] Core packages installed, ML features may be limited
        )
    )
)

echo [DEBUG] Moving to step 5...
echo.

echo [STEP 5] Finding available port...
echo [DEBUG] About to run port detection script

REM Simple port detection - create temporary script
echo import socket > temp_port_script.py
echo for port in range(8002, 8020): >> temp_port_script.py
echo     try: >> temp_port_script.py
echo         s = socket.socket() >> temp_port_script.py
echo         s.bind(('localhost', port)) >> temp_port_script.py
echo         s.close() >> temp_port_script.py
echo         print(f'SELECTED_PORT:{port}') >> temp_port_script.py
echo         break >> temp_port_script.py
echo     except: >> temp_port_script.py
echo         continue >> temp_port_script.py
echo else: >> temp_port_script.py
echo     print('SELECTED_PORT:8002') >> temp_port_script.py

python temp_port_script.py > temp_port.txt 2>nul
del temp_port_script.py

echo [DEBUG] Port detection script completed
type temp_port.txt

for /f "tokens=2 delims=:" %%a in (temp_port.txt) do set SELECTED_PORT=%%a
del temp_port.txt

if "!SELECTED_PORT!"=="" set SELECTED_PORT=8002

echo [SUCCESS] Selected port: !SELECTED_PORT!

echo [DEBUG] Moving to step 6...
echo.

echo [STEP 6] Checking configuration...
echo [DEBUG] Looking for .env file
if exist ".env" (
    echo [SUCCESS] Configuration file .env found
) else (
    echo [WARNING] .env file not found - running in demo mode
    echo [INFO] Create .env with Azure OpenAI credentials for full functionality
)

echo [DEBUG] Moving to final step...
echo.

echo [STEP 7] Starting RecApp Premium on port !SELECTED_PORT!...
echo [DEBUG] About to run: python main.py !SELECTED_PORT!
echo.
echo ========================================================
echo   ACCESS YOUR APPLICATION:
echo.
echo   Web Interface:     http://localhost:!SELECTED_PORT!
echo   API Documentation: http://localhost:!SELECTED_PORT!/docs
echo   Health Check:      http://localhost:!SELECTED_PORT!/health
echo.
echo   Press Ctrl+C to stop the server
echo ========================================================
echo.

echo [DEBUG] Launching main.py with port argument
python main.py !SELECTED_PORT!

echo.
echo [DEBUG] main.py execution completed
echo [INFO] RecApp Premium stopped
echo [DEBUG] End of script execution
pause