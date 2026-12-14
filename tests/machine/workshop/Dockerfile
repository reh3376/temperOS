# The test machine's workshop. ../run builds it from the two pins in ../workshop.pin, with this
# folder's parent as the build context. Nothing here is a temperOS image.
ARG BASE
FROM ${BASE}
ARG SNAPSHOT
ENV DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8
COPY ubuntu.conf workshop/setup.sh /opt/workshop/
RUN bash /opt/workshop/setup.sh "${SNAPSHOT}"
# ../run finds what Docker's builder keeps of this build by these paths, and removes it.
COPY . /opt/test-machine
WORKDIR /opt/test-machine
# Every installed package is held to the snapshot, and every version is printed.
RUN python3 -I stage.py pins "${SNAPSHOT}"
