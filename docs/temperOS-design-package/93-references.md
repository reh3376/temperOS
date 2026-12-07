# temperOS References

Sources consulted during the design interview on 2026-12-07. Web sources were read on that date.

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

## Standards referenced

- IEC 62443-4-1, 62443-4-2 (industrial automation and control system security)
- NIST SP 800-171 (protecting CUI), NIST SP 800-82 (OT security)
- FIPS 140-3 (cryptographic modules)
- ISA-95, ISA-88, ISA-TR88.00.02 (PackML)
- IEEE 1588 (PTP), IEEE 802.1AS (gPTP), IEEE 802.1Qbv (scheduled traffic)
- OPC UA, MTConnect, MQTT 5, Sparkplug B
- UCUM (Unified Code for Units of Measure)
- CGPM 2022, Resolution 4 (planned retirement of leap seconds by 2035)
