# Dockerfile for research-oriented Apache webserver (DECOY/RESEARCH USE ONLY)
# IMPORTANT: Do NOT deploy vulnerable Apache versions publicly. Use patched official images in production.

FROM httpd:2.4

# Copy site content and add a small include file for our decoy-specific settings.
# We avoid overwriting the base image's httpd.conf so the default module loading (MPM)
# remains intact. Instead, append an Include to the base httpd.conf that pulls in
# our decoy configuration.
COPY apache.conf /usr/local/apache2/conf/extra/decoy.conf
COPY html/ /usr/local/apache2/htdocs/

# Ensure the extra directory exists and include our decoy config from the default httpd.conf
RUN mkdir -p /usr/local/apache2/conf/extra \
 && mkdir -p /usr/local/apache2/logs \
 && echo "\n# Include decoy-specific settings (added by Dockerfile)\nIncludeOptional conf/extra/decoy.conf\n" >> /usr/local/apache2/conf/httpd.conf

# Expose standard HTTP port
EXPOSE 80

# Default command provided by base image will run httpd
# To run locally with mounted logs: docker run -p 8080:80 -v "$(pwd)/webserver/logs:/usr/local/apache2/logs" webserver:local
