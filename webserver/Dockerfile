# Dockerfile for research-oriented Apache webserver (DECOY/RESEARCH USE ONLY)
# IMPORTANT: Do NOT deploy vulnerable Apache versions publicly. Use patched official images in production.
FROM httpd:2.4

# Copy custom Apache config and site content
COPY apache.conf /usr/local/apache2/conf/httpd.conf
COPY html/ /usr/local/apache2/htdocs/

# Create a logs directory that can be mounted
RUN mkdir -p /usr/local/apache2/logs

# Expose standard HTTP port
EXPOSE 80

# Default command provided by base image will run httpd
# To run locally with mounted logs: docker run -p 8080:80 -v "$(pwd)/webserver/logs:/usr/local/apache2/logs" webserver:local
