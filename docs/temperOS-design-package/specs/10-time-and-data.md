# Spec 10: Time and Data

| | |
|---|---|
| Version | 0.1 (design baseline) |
| Date | 2026-12-07 |
| Decisions | [ADR-008](../adr/ADR-008-dual-timestamps.md), [ADR-009](../adr/ADR-009-ptp-clock-hierarchy.md), [ADR-010](../adr/ADR-010-tai-time-scale.md), [ADR-011](../adr/ADR-011-bitemporal-append-only.md), [ADR-012](../adr/ADR-012-storage-contract.md), [ADR-013](../adr/ADR-013-isa95-88-canonical-model.md), [ADR-014](../adr/ADR-014-quality-and-units.md), [ADR-015](../adr/ADR-015-tiered-retention.md), [ADR-016](../adr/ADR-016-edge-ride-through.md) |

## Summary

Every value in temperOS carries two timestamps in TAI, a record of how good the clock behind them was, an OPC UA-aligned quality, a UCUM unit, its ISA-95/88 context and a deterministic identity. Values are stored bitemporally and never overwritten. Together these let temperOS answer three questions for any value at any time: when it happened, how sure we are of that, and when the system knew it.

## 1. Time authority

### 1.1 Clock hierarchy

| Element | Role |
|---|---|
| Site grandmaster | PTP grandmaster locked to GNSS. Specified holdover oscillator for GNSS loss. |
| Line servers | PTP boundary clocks for their edge nodes. 802.1AS (gPTP) alongside IEEE 1588 where TSN is in use. |
| Edge gateways | PTP clients with hardware timestamping NICs. |
| Plant nodes and stations | PTP clients where hardware allows, NTP otherwise. |
| Fallback | NTP from the plant tier when PTP is unavailable. Use of the fallback is recorded in clock quality. |

The time authority agent (in the core on every node) disciplines the system clock, monitors the PTP or NTP state and publishes clock quality to the data plane agent through its local API.

### 1.2 Clock quality record

Every timestamp the platform creates is accompanied by a clock quality record:

| Field | Meaning |
|---|---|
| `source` | `ptp`, `gptp`, `ntp`, `holdover`, `free_running` |
| `state` | Servo state from the time authority (for example locked, tracking, holdover) |
| `est_offset_ns` | Estimated offset from the grandmaster at stamping time |
| `gm_identity` | Grandmaster clock identity |
| `gnss_locked` | Whether the grandmaster had a GNSS lock |

Clock quality is stored per change, not per value. Values reference the clock quality interval in effect when they were stamped.

### 1.3 Time scale

- All stored timestamps are **TAI nanoseconds since 1970-01-01 00:00:00 TAI**, as signed 64-bit integers.
- A **governed leap-second table** (a versioned FxTS spec artifact) converts TAI to UTC. Leap seconds are scheduled to be retired by 2035, but historical conversion still needs the table.
- Conversion to UTC or site local time happens **only at display and export**. Each site declares its time zone in its site spec.
- Tools that expect UTC are given conversion views; they never write UTC back into the store.

## 2. The value envelope

Every value moves and is stored in a common envelope. Field names are illustrative; the binding definitions live in the FxTS canonical model spec.

| Field | Type | Notes |
|---|---|---|
| `value_id` | bytes | Deterministic identity: hash of `signal_id`, authoritative event time and `version`. Used as the NATS message ID and the store's idempotency key. |
| `signal_id` | string | ISA-95 path of the signal |
| `value` | typed | Scalar, array or structure as declared by the signal class |
| `unit` | string | UCUM code |
| `quality` | code | OPC UA-aligned: Good, Uncertain or Bad, with substatus |
| `t_device` | int64, nullable | Device timestamp (TAI ns) if the device provides one |
| `t_gateway` | int64 | Gateway timestamp (TAI ns) applied by the edge data plane agent |
| `t_authority` | enum | `device` or `gateway`, as named by the signal class spec |
| `t_valid` | int64 | Valid time; equals the authoritative timestamp |
| `t_record` | int64 | Record time; assigned by the store at commit |
| `clock_ref` | ref | Clock quality interval in effect at stamping |
| `acquisition` | struct | Mode (`poll`, `subscription`, `report_by_exception`), sampling interval, driver ID and version |
| `context` | struct | Equipment, ISA-88 batch, unit procedure, operation and phase references |
| `data_class` | string | Retention and handling class, including CUI labels ([ADR-030](../adr/ADR-030-cui-enclave.md)) |
| `version` | int | 0 for the original; increments with each correction |
| `supersedes` | bytes, nullable | `value_id` of the version this one corrects |
| `provenance` | struct | Node identity and the spec versions applied |

### 2.1 Which timestamp is authoritative

The signal class spec names the authority. Typical rules:

| Signal source | Authority | Why |
|---|---|---|
| OPC UA server with a disciplined clock | `device` | The source timestamp is closest to the physical event |
| Logix tag read by poll | `gateway` | No device timestamp exists for a polled tag |
| Logix tag with a PLC-stamped event (for example a sequence-of-events buffer) | `device` | The PLC timestamped the event; the gateway only reads it later |
| Modbus register | `gateway` | No device timestamp |
| MTConnect sample | `device` if the agent's clock is disciplined, else `gateway` | Decided per site spec |

Both timestamps are always stored. The difference between them, measured over time, is a data quality signal that exposes drifting device clocks.

## 3. Bitemporal semantics

- **Valid time** (`t_valid`) is when the event happened. **Record time** (`t_record`) is when the store committed it.
- **Late data** is inserted with its true valid time and a later record time. Nothing earlier changes.
- **Corrections** are new versions with `version` incremented and `supersedes` pointing at the corrected value. The original remains queryable.
- **As-of queries** return the world as the system knew it at a given record time. This is the basis for audits, investigations and leakage-free AI training sets.
- **Nothing is deleted** except by governed retention expiry, which is itself recorded ([section 7](#7-retention-and-ride-through)).

## 4. Identity and idempotency

- `value_id` is computed at the edge, before the first durable write.
- Every hop (edge log, NATS, line store, plant store, enterprise copy) treats `value_id` as an idempotency key. Replays and duplicates have no effect.
- Ordering is by timestamp, not by arrival. The transport is not required to preserve global order.

## 5. Canonical model and context

- The canonical model is the ISA-95 equipment hierarchy, signal classes and ISA-88 batch context, defined in FxTS specs ([ADR-013](../adr/ADR-013-isa95-88-canonical-model.md)).
- Context attaches **at the edge**, at ingest. Downstream systems never have to reconstruct which batch or unit a value belonged to.
- State models follow Forge's FmsTS (machine state) and FpsTS (process state) frameworks. Equipment and equipment-phase state are owned at the PLC; procedure and allocation state are owned in the MES. Binding rules between ISA-88 recipe-element states and equipment states are FxTS-governed.
- OPC UA and Sparkplug B are mapped in and out of the model by mapping specs.

## 6. Quality and units

### 6.1 Quality model

Quality follows OPC UA's three severities with substatus. Drivers map native indicators into it by spec:

| Protocol | Native quality | Mapping approach |
|---|---|---|
| OPC UA | StatusCode | Carried through directly |
| EtherNet/IP (CIP) | Usually none per tag | Derived: connection status, read errors, staleness against the expected update rate, configured range checks |
| Modbus TCP/RTU | None | Derived: exception responses, timeouts, staleness, range checks |
| MTConnect | `UNAVAILABLE` values, Condition (Normal, Warning, Fault) | `UNAVAILABLE` maps to Bad; Condition is carried as its own signal and influences quality per spec |

Examples of derived substatus: a value held after a communication timeout becomes Uncertain (last usable value); a read error becomes Bad (communication error); a value outside its engineering range becomes Uncertain (engineering units exceeded).

### 6.2 Units

- Every value carries a UCUM unit code. Free-text units are not accepted.
- Unit conversions are computed from UCUM, not hand-written tables.
- Downsampling, aggregation and unit conversion are recorded as lineage on the derived values.

## 7. Retention and ride-through

| Tier | Keeps | Governed by |
|---|---|---|
| Edge | Every value until the upstream store confirms commit, plus a buffer | Ride-through guarantee: **7 days at rated load** ([ADR-016](../adr/ADR-016-edge-ride-through.md)) |
| Line | Weeks at full resolution | Line retention spec |
| Plant | Per data class (for example quality records and batch records for their regulatory periods) | Data-class retention specs |
| Archive | Expired plant data, immutable | Archive spec; legal holds |

- When an edge log approaches capacity, data-class specs decide which classes downsample first. Downsampling is recorded as a quality and lineage event. Nothing is silently dropped.
- Expiry is an append-only event in the platform's own records.
- A legal hold on a data class or a time range blocks expiry until it is released.

## 8. Storage contract requirements

Any storage engine must pass the FxTS storage contract's conformance suite, which tests at least:

1. Idempotent insert by `value_id`.
2. Bitemporal as-of queries by valid time and record time.
3. Correction chains (`supersedes`) and their visibility in as-of queries.
4. Durability: no confirmed commit is lost under repeated and correlated power cuts.
5. Retention expiry, legal holds and recorded expiry events.
6. Throughput and query latency targets per tier hardware profile.
7. TAI time handling, including timestamps that fall inside historical leap seconds.

The defaults are an embedded append-only log at the edge and TimescaleDB at line and plant.

## 9. Details to specify in Phase 0 and Phase 1

- Exact hash construction for `value_id`.
- Clock quality thresholds that downgrade value quality (for example holdover beyond a set duration).
- Rated load per edge hardware profile and the resulting storage size.
- Default retention periods per data class.
- Leap-second table source and update process.
