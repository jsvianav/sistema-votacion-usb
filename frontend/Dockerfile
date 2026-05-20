FROM nginx:alpine

# Configuración personalizada de Nginx
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Archivos estáticos del frontend
COPY index.html /usr/share/nginx/html/index.html

EXPOSE 80
