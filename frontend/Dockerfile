FROM nginx:alpine

RUN apk update \
    && apk upgrade \
    && rm -rf /var/cache/apk/* \
    && mkdir -p /tmp/nginx/client_temp \
                /tmp/nginx/proxy_temp \
                /tmp/nginx/fastcgi_temp \
                /tmp/nginx/uwsgi_temp \
                /tmp/nginx/scgi_temp \
    && chown -R 101:101 /tmp/nginx /var/cache/nginx /var/run \
    && sed -i '/^[[:space:]]*user[[:space:]]/d; s#^[[:space:]]*pid[[:space:]].*;#pid /tmp/nginx.pid;#' /etc/nginx/nginx.conf

COPY . /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

RUN chown -R 101:101 /usr/share/nginx/html

USER 101:101

EXPOSE 8080

CMD ["nginx", "-g", "daemon off;"]
