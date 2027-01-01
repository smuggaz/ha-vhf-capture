ARG BUILD_FROM
FROM $BUILD_FROM

RUN apk add --no-cache rtl-sdr sox jq bash inotify-tools python3 py3-pip mosquitto-clients \
    && pip3 install --no-cache-dir --break-system-packages wyoming

COPY run.sh /
COPY transcribe.py /
RUN chmod a+x /run.sh /transcribe.py

CMD [ "/run.sh" ]
