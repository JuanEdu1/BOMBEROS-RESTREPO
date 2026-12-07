# Portal de certificados (Django + gunicorn). Railway inyecta $PORT en runtime.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DATA_DIR=/data

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Los estáticos se recogen en la imagen: en runtime el disco puede ser de solo
# lectura salvo el volumen. Se ejecuta con DEBUG=0 (los valores de abajo son
# de usar y tirar) porque solo así se genera el manifiesto que WhiteNoise
# exigirá en producción; con DEBUG=1 se usaría el almacenamiento simple y el
# primer request fallaría con "Missing staticfiles manifest entry".
RUN SECRET_KEY=solo-para-construir-la-imagen ALLOWED_HOSTS=localhost \
    python manage.py collectstatic --noinput --clear

EXPOSE 8080

# Se ejecuta como root a propósito: el volumen de Railway se monta con dueño
# root y un usuario sin privilegios no podría escribir los certificados.
# clearsessions borra las sesiones vencidas: cada consulta anónima por cédula
# (app bomberil) crea una, y sin esto la tabla crece sin control.
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py clearsessions && python manage.py crear_admin && exec gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8080} --workers ${WEB_CONCURRENCY:-2} --timeout 120 --access-logfile - --error-logfile -"]
