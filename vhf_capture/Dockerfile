ARG BUILD_FROM
FROM $BUILD_FROM

RUN apk add --no-cache \
    rtl-sdr rtl-sdr-dev sox jq bash inotify-tools python3 py3-pip \
    build-base cmake git libconfig-dev lame-dev fftw-dev \
    && git clone --depth 1 https://github.com/rtl-airband/RTLSDR-Airband.git /tmp/airband \
    && cmake -B /tmp/airband/build -S /tmp/airband -DPLATFORM=generic -DNFM=1 -DPULSE=0 -DMP3=0 \
    && cmake --build /tmp/airband/build -j"$(nproc)" \
    && cmake --install /tmp/airband/build \
    && rm -rf /tmp/airband \
    && apk del build-base cmake git rtl-sdr-dev \
    && pip3 install --no-cache-dir --break-system-packages wyoming paho-mqtt

COPY run.sh /
COPY transcribe.py /
COPY scanner.py /
RUN chmod a+x /run.sh /transcribe.py /scanner.py

CMD [ "/run.sh" ]
