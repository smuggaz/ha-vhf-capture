ARG BUILD_FROM
FROM $BUILD_FROM

RUN apk add --no-cache rtl-sdr sox jq bash inotify-tools

COPY run.sh /
RUN chmod a+x /run.sh

CMD [ "/run.sh" ]
