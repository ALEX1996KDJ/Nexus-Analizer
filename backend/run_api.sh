#!/bin/bash
cd "$(dirname "$0")"

# Activar entorno virtual
if [ -d "redes" ]; then
    source redes/bin/activate
    echo "✅ Entorno virtual activado"
elif [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Entorno virtual activado"
else
    echo "⚠️  No se encontró entorno virtual"
fi

# Verificar que estamos en la carpeta backend
if [ ! -f "requirements.txt" ]; then
    echo "❌ No estás en la carpeta backend"
    exit 1
fi

# Verificar dependencias
echo "🔍 Verificando dependencias..."
python -c "import fastapi, scapy" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Instalando dependencias faltantes..."
    pip install -r requirements.txt
fi

# Crear carpetas necesarias
mkdir -p data logs

# Iniciar servidor
echo "🚀 Iniciando Nexus Analyzer API..."
echo "🌐 URL: http://localhost:8000"
echo "📚 Docs: http://localhost:8000/api/docs"
echo "📁 Data: $(pwd)/data"
echo "🪵 Logs: $(pwd)/logs"
echo ""
echo "Presiona Ctrl+C para detener"

# Ejecutar servidor
python -m src.api.main
