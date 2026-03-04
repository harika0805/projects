@echo off
echo ==================================================
echo      SMART ATTENDANCE SYSTEM SETUP & RUN
echo ==================================================
echo.

echo [Step 1] Checking Python installation...
python --version
IF %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Python is not found! 
    echo Please install Python from python.org and check "Add to PATH" during installation.
    pause
    exit /b
)

echo.
echo [Step 2] Installing required libraries...
:: Using 'python -m pip' ensures we install to the same Python that runs the app
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

IF %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Installation failed. 
    echo If the error mentions "cmake" or "dlib", you need to install "Desktop development with C++" 
    echo from the Visual Studio Community installer.
    echo.
    pause
    exit /b
)

echo.
echo [Step 3] Starting the App...
echo Open your browser to: http://127.0.0.1:5000
echo.
python app.py

pause