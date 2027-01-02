ARG BUILD_FROM
FROM $BUILD_FROM

RUN apk add --no-cache \
    rtl-sdr librtlsdr-dev sox jq bash inotify-tools python3 py3-pip \
    build-base cmake git pkgconfig libconfig-dev lame-dev fftw-dev \
    && git clone --depth 1 https://github.com/rtl-airband/RTLSDR-Airband.git /tmp/airband \
    && cmake -B /tmp/airband/build -S /tmp/airband -DPLATFORM=generic -DNFM=ON -DPULSE=OFF -DMP3=OFF \
    && cmake --build /tmp/airband/build -j"$(nproc)" \
    && cmake --install /tmp/airband/build \
    && rm -rf /tmp/airband \
    && apk del build-base cmake git pkgconfig librtlsdr-dev \
    && pip3 install --no-cache-dir --break-system-packages wyoming paho-mqtt

COPY run.sh /
COPY transcribe.py /
COPY scanner.py /
RUN chmod a+x /run.sh /transcribe.py /scanner.py

CMD [ "/run.sh" ]
