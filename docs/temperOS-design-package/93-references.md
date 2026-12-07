# temperOS References

Sources consulted during the design interview on 2026-12-07. Web sources were read on that date. Sources added in version 0.2 are in their own section. They were read during the plan review of the same day.

## Transport

- Jepsen, "NATS 2.12.1" analysis (December 2025): https://jepsen.io/analyses/nats-2.12.1
- Synadia, response to the Jepsen report (December 2025): https://www.synadia.com/blog/jepsen-nats-2-12-1
- NATS documentation, JetStream headers including `Nats-Msg-Id` deduplication: https://docs.nats.io/reference/jetstream/api/headers
- Synadia, JetStream delivery guarantees and idempotent consumers: https://www.synadia.com/blog/jetstream-reliable-delivery-dlq-replay
- NATS documentation, connecting MQTT devices: https://docs.nats.io/learn/mqtt/
- nats-server discussion on MQTT 5.0 support: https://github.com/nats-io/nats-server/discussions/8362
- NATS 2.14 release notes: https://docs.nats.io/release-notes/whats_new/whats_new_214
- CNCF and Synadia agreement on NATS (May 2025): https://www.cncf.io/blog/2025/05/01/cncf-and-synadia-align-on-securing-the-future-of-the-nats-io-project/
- Eclipse Sparkplug specification: https://www.eclipse.org/tahu/spec/sparkplug_spec.pdf

## Ubuntu and Canonical

- Real-time Ubuntu (26.04 real-time kernel availability): https://ubuntu.com/realtime-kernel
- ServeTheHome, Ubuntu 26.04 LTS release coverage: https://www.servethehome.com/ubuntu-26-04-lts-moving-the-industry-forward-with-linux-7-0-and-more/
- Canonical intellectual property rights policy: https://ubuntu.com/legal/IP
- Canonical embedding FAQ (preinstalled Ubuntu requires an agreement): https://canonical.com/partners/isv-program/embedding-faq
- Ubuntu Pro for Devices: https://ubuntu.com/pro/devices

## Security and regulation

- US Department of Defense CIO, CMMC program and phased implementation: https://dodcio.defense.gov/cmmc/About
- Travers Smith, EU Cyber Resilience Act reporting requirements: https://www.traverssmith.com/knowledge/knowledge-container/the-eu-cyber-resilience-acts-vulnerability-and-incident-reporting-requirements-are-now-live/
- PwC Switzerland, EU Cyber Resilience Act reporting timelines: https://www.pwc.ch/en/insights/regulation/eu-cyber-resilience-act.html
- IBM X-Force Threat Intelligence Index 2026, industry trends: https://www.ibm.com/think/premium/threat-intelligence-report-industry-trends

## Default terminal

- Velocitty repository (read directly on 2026-12-07; version 1.1.1): https://github.com/xapp-project/velocitty
- Phoronix, Linux Mint October 2026 status report: https://phoronix.com/news/Linux-Mint-October-2026

## Name search (preliminary, not a legal clearance)

- TEMPER, Unnbound Inc, serial 99541108 (pending, Class 42): https://markinton.com/trademark/temper-99541108
- TEMPER, Temper Systems, serial 98177640 (abandoned June 2025): https://markinton.com/trademark/temper-98177640
- TEMPERED NETWORKS registrations: https://trademark.justia.com/864/37/tempered-86437666.html and https://trademark.justia.com/864/37/tempered-86437661.html
- Portuguese meaning of "temperos": https://www.dicio.com.br/temperos/
- temperos.com registration record: https://rdap.verisign.com/com/v1/domain/temperos.com

## Added in version 0.2

### Base, image and boot

- Canonical, intellectual property rights policy: https://canonical.com/legal/intellectual-property-policy
- Canonical, Ubuntu Pro service description: https://canonical.com/legal/ubuntu-pro-description
- Ubuntu release cycle, including FIPS status per release: https://ubuntu.com/about/release-cycle
- Ubuntu Pro for Devices pricing: https://ubuntu.com/pricing/devices
- Ubuntu Pro client, compatibility matrix: https://documentation.ubuntu.com/pro-client/en/latest/references/compatibility_matrix/
- systemd-sysext(8) as shipped in Ubuntu 26.04: https://manpages.ubuntu.com/manpages/resolute/en/man8/systemd-sysext.8.html
- systemd, Automatic Boot Assessment: https://systemd.io/AUTOMATIC_BOOT_ASSESSMENT/
- shim-review, the review process for a Microsoft-signed shim: https://github.com/rhboot/shim-review
- IncusOS announcement (7 November 2025): https://stgraber.org/2025/11/07/introducing-incusos/
- IncusOS security reference: https://linuxcontainers.org/incus-os/docs/main/reference/security/
- Ubuntu snapshot service: https://snapshot.ubuntu.com/

### Data and durability

- PostgreSQL 18 documentation, log-shipping standby servers: https://www.postgresql.org/docs/18/warm-standby.html
- Patroni, replication modes: https://patroni.readthedocs.io/en/latest/replication_modes.html
- Zheng and others, "Understanding the Robustness of SSDs under Power Fault", USENIX FAST '13: https://www.usenix.org/conference/fast13/technical-sessions/presentation/zheng
- TimescaleDB 2.25.1 copyright file in Ubuntu's archive: https://changelogs.ubuntu.com/changelogs/pool/universe/t/timescaledb/timescaledb_2.25.1+dfsg-1/copyright
- TimescaleDB editions: https://www.tigerdata.com/docs/about/latest/timescaledb-editions
- Timescale License text: https://github.com/timescale/timescaledb/blob/main/tsl/LICENSE-TIMESCALE
- NATS server in Ubuntu 26.04's archive: https://launchpad.net/ubuntu/resolute/+source/nats-server
- nats-server releases: https://github.com/nats-io/nats-server/releases
- nats-server issue 7549, one of the four that Jepsen left open: https://github.com/nats-io/nats-server/issues/7549

### Security, regulation and delivery

- Holland & Knight, suspension of CMMC Phase 2 (July 2026): https://hklaw.com/en/insights/publications/2026/07/dow-suspends-cmmc-phase-ii-requirements
- Implementing Regulation (EU) 2025/2392, product classes under the Cyber Resilience Act: https://eur-lex.europa.eu/eli/reg_impl/2025/2392/oj/eng
- Civil Infrastructure Platform, IEC 62443-4-1 assessment result: https://cip-documents.readthedocs.io/en/latest/iec-62443-assessment/iec-62443-4-1/iec-62443-4-1-assessment-result.html

## Standards referenced

- IEC 62443-4-1, 62443-4-2 (industrial automation and control system security)
- NIST SP 800-171 (protecting CUI), NIST SP 800-82 (OT security)
- FIPS 140-3 (cryptographic modules)
- ISA-95, ISA-88, ISA-TR88.00.02 (PackML)
- IEEE 1588 (PTP), IEEE 802.1AS (gPTP), IEEE 802.1Qbv (scheduled traffic)
- OPC UA, MTConnect, MQTT 5, Sparkplug B
- UCUM (Unified Code for Units of Measure)
- CGPM 2022, Resolution 4 (planned retirement of leap seconds by 2035)
