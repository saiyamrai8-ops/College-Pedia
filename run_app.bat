@echo off
title College Semester RAG Assistant
echo ========================================================
echo   Launching College Semester RAG & Exam Assistant...
echo ========================================================
set "PATH=%LOCALAPPDATA%\Programs\Python\Python311;%LOCALAPPDATA%\Programs\Python\Python311\Scripts;%PATH%"
python -m streamlit run app.py
pause
