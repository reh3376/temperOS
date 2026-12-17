# The test machine's workshop. ../run builds it from the pins in ../workshop.pin, with this
# folder's parent as the build context and the core image's definition, os/core/ of the
# repository, as a second one named "core". Nothing here is a temperOS image.
ARG BASE
FROM ${BASE}
ARG SNAPSHOT
ARG MKOSI
ARG MKOSI_SHA256
ENV DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8
COPY ubuntu.conf workshop/setup.sh /opt/workshop/
RUN bash /opt/workshop/setup.sh "${SNAPSHOT}"
# The mkosi that builds the core image: upstream's source at the pinned commit. Docker's builder
# fetches the archive and refuses one with another hash. It is unpacked and never installed.
ADD --checksum=sha256:${MKOSI_SHA256} https://github.com/systemd/mkosi/archive/${MKOSI}.tar.gz /opt/workshop/mkosi.tar.gz
RUN tar -xzf /opt/workshop/mkosi.tar.gz -C /opt && test -x "/opt/mkosi-${MKOSI}/bin/mkosi"
# ../run finds what Docker's builder keeps of this build by these paths, and removes it.
COPY --from=core . /opt/workshop/core
COPY . /opt/test-machine
WORKDIR /opt/test-machine
# Every installed package is held to the snapshot, the archive of mkosi's source to its hash, and
# every version is printed.
RUN python3 -I stage.py pins "${SNAPSHOT}"
