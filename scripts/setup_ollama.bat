@echo off
REM ===========================================
REM CSMJU Robot - Ollama Docker Setup Script
REM ===========================================

echo ==========================================
echo   CSMJU Robot - Setting up Ollama Docker
echo ==========================================

echo.
echo [1/3] Starting Ollama container...
docker-compose up -d ollama

echo.
echo [2/3] Waiting for Ollama to start...
timeout /t 10 /nobreak > nul

echo.
echo [3/3] Pulling LLM model (this may take a while)...
docker exec -it csmju-ollama ollama pull llama3.2

echo.
echo ==========================================
echo   Ollama is ready!
echo   API: http://localhost:11434
echo ==========================================
echo.
pause
