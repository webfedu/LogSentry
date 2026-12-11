English Version

LogSentry — Project Purpose

1. Overview

LogSentry is an educational and practical centralized log collection, processing, and analysis system designed to monitor information security, detect suspicious activity and potential threats, and generate security incidents from events collected across multiple sources.

The system provides centralized log processing, data normalization, rule-based and threshold analysis, basic behavioral analysis, and anomaly detection. Based on the analysis results, LogSentry generates alerts and security incidents, assigns severity levels, and provides tools for further investigation.

2. Primary Purpose

The primary purpose of LogSentry is to automate the monitoring, analysis, and detection of events that may indicate information security violations or abnormal behavior within IT infrastructure.

The system is designed to work with logs from operating systems, servers, network devices, and software applications.

3. Core Features

Collection and centralized storage of logs from multiple sources.

Log parsing, processing, and normalization.

Event classification by type and severity.

Detection of suspicious activity using MVP rule-based, threshold, and simple behavioral analysis.
Adaptive behavioral profiles and advanced anomaly detection are future development.

Correlation of related events.

Automated security incident generation.

Incident classification by severity.

Event history search, filtering, and analysis.

Statistical analysis and report generation.

Access to system management and data through a REST API.
REST API ingestion of external logs is future development.

4. Scope and Limitations

LogSentry focuses on security monitoring, log analysis, and potential threat detection. It does not perform automatic user blocking, infrastructure configuration changes, or active attack mitigation.

Detected threats are treated as indicators that require further analysis and, when necessary, validation by a security specialist.
The system uses selected SIEM concepts but is not positioned as a complete enterprise SIEM platform.

5. Technology Stack

The project is developed using Python, Django, and Django REST Framework. PostgreSQL is planned as the primary database.

The architecture emphasizes modularity, testability, extensibility, and integration capabilities.

Future development may expand LogSentry's capabilities through additional sources and analysis methods while preserving its educational and practical scope.