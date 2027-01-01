ARG BUILD_FROM
FROM $BUILD_FROM

RUN apk add --no-cache rtl-sdr sox jq bash inotify-tools python3 py3-pip \
    && pip3 install --no-cache-dir --break-system-packages wyoming paho-mqtt

COPY run.sh /
COPY transcribe.py /
COPY scanner.py /
RUN chmod a+x /run.sh /transcribe.py /scanner.py

CMD [ "/run.sh" ]
