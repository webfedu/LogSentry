# Threat Scope — LogSentry

## 1. Document Purpose

This document defines the cybersecurity threat detection scope of LogSentry, including the types of suspicious activity the system is expected to identify and their implementation priorities.

The goal is to focus on real and relevant threats without attempting to build a universal protection system against every type of attack.

## 2. Core Principle

LogSentry is a passive security monitoring and threat detection system.

It analyzes event logs, identifies indicators of suspicious activity, correlates related events, and generates incidents for further investigation.

LogSentry does not automatically block users, processes, network connections, or perform other active response actions.

Detected suspicious activity is not automatically considered a confirmed attack.

## 3. Priority Detection Areas

### 3.1. Account Compromise

Identifying indicators that an account may be used by an unauthorized person.

Examples:

- unusual login sequences;
- successful authentication following multiple failed attempts;
- unusual activity after authentication;
- suspicious privilege changes;
- combinations of suspicious events associated with the same account.

This is one of LogSentry's key capabilities.

### 3.2. Authentication Attacks

Identifying suspicious attempts to gain access to a system.

Examples:

- repeated failed login attempts;
- login attempts targeting multiple accounts;
- unusual authentication request volumes;
- suspicious activity originating from multiple IP addresses.

### 3.3. Web Application Attacks

Identifying indicators of attempts to exploit web application vulnerabilities.

Examples:

- SQL Injection indicators;
- Path Traversal indicators;
- suspicious requests targeting administrative resources;
- unusual or malformed HTTP requests;
- repeated requests potentially indicating automated activity.

### 3.4. Privilege Abuse

Identifying suspicious privilege changes and misuse of privileged accounts.

Examples:

- unexpected administrative privilege assignments;
- unusual privileged account usage;
- access control configuration changes;
- suspicious activity following privilege escalation.

### 3.5. Suspicious System Activity

Identifying unusual system actions that may indicate system compromise.

Examples:

- unexpected system configuration changes;
- unusual application or service execution;
- suspicious account modifications;
- abnormal system process activity.

Detection depends on the availability of relevant system logs.

## 4. Extended Detection Areas

The following areas may be implemented after the initial release:

- **Ransomware Indicators** — activity patterns potentially associated with ransomware.
- **Data Exfiltration** — indicators of possible unauthorized data transfer.
- **Reconnaissance** — indicators of system discovery and scanning.
- **Cloud Account Abuse** — suspicious activity involving cloud service accounts.
- **Malware Indicators** — indicators of malicious software activity.

These areas require additional data sources and specialized detection rules.

## 5. Detection Principles

LogSentry should support the following approaches:

1. **Rule-based Detection** — detection using predefined rules and conditions.
2. **Threshold-based Detection** — detection based on configurable thresholds.
3. **Event Correlation** — linking related events by time, user, IP address, and other attributes.
4. **Basic Behavioral Analysis** — identifying simple deviations from normal user and system behavior in the MVP.
5. **Risk Assessment** — evaluating the severity of combined suspicious events.

Adaptive behavioral profiles and more advanced anomaly detection are future development.
Rule-based and threshold-based detection, basic behavioral deviations, and basic event correlation are included in the MVP.
The approaches are introduced incrementally.

## 6. Detection Result Classification

The system should distinguish between:

- **Event** — an individual recorded occurrence.
- **Suspicious Activity** — an event or group of events matching a suspicious pattern.
- **Alert** — a notification about detected suspicious activity.
- **Incident** — a collection of related events and alerts requiring investigation.

Detection results should include an explanation of the triggering conditions and references to related events.

For MVP Alert Management, every alert should expose its severity and details,
use one of the statuses New, In Progress, Resolved, or False Positive,
and may be assigned to an analyst or linked to an incident.

## 7. System Limitations

LogSentry:

- does not guarantee detection of all attacks;
- does not replace antivirus or EDR solutions;
- does not perform automated response actions;
- cannot analyze events for which no information is available in the collected logs;
- must not treat every suspicious event as a confirmed security incident.

## 8. Relevance and Adaptability

Threat categories and detection rules should be periodically reviewed based on current cybersecurity threat reports, industry standards, and emerging attack techniques.

The system architecture must allow detection rules to be added, modified, and disabled without rewriting the core Detection Engine.

MITRE ATT&CK is intended to support attack technique classification, while future integration with the Sigma detection rule format should be considered.

## 9. Success Criteria

LogSentry meets the defined detection scope when it can:

- collect the required event logs;
- identify the specified types of suspicious activity;
- correlate related events;
- explain why a detection rule was triggered;
- generate incidents for further investigation;
- extend its detection capabilities as new threats emerge.
