#!/bin/bash

# DubVox One-Click Execution Script

echo "------------------------------------------------"
echo "   DubVox: Natural Video Translator (English)   "
echo "------------------------------------------------"

# 1. 检查 Python 环境
if ! command -v python3.12 &> /dev/null
then
    echo "Error: python3.12 could not be found. Please install Python 3.12."
    exit 1
fi

# 2. 检查依赖并安装 (静默模式)
echo "Checking dependencies..."
python3.12 -m pip install -r requirements.txt --break-system-packages &> /dev/null

# 3. 运行配音流水线
echo "Starting DubVox Pipeline..."
python3.12 dub_pipeline.py

echo ""
echo "------------------------------------------------"
echo "   Process Complete! Check the 'output' folder. "
echo "------------------------------------------------"
