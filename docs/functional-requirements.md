# LogSentry — Functional Requirements

## 1. Log Sources Management
- Register, update, and remove log sources.
- Support Linux, Nginx/Apache, and Django application sources in the MVP.
- Windows and other additional source types are V2/future development.
- Store source metadata and configuration.
- Track source activity and availability.
- Provide source-specific log statistics.

## 2. Log Collection
- Import log files manually.
- Receive log data through a REST API in V2/future development.
- Perform file upload through the Web Dashboard in the MVP.
- Support multiple log formats.
- Validate incoming data.
- Record log ingestion timestamps.
- Handle log entries through batch processing.
- Detect duplicate records.
- Recognize repeated uploads of an identical file.
- Prevent repeated creation of events and alerts.
- Track ingestion errors.
- Store import history, results, and errors.

## 3. Log Processing and Normalization
- Parse logs from different formats.
- Extract structured information.
- Normalize timestamps and time zones.
- Identify event severity and type.
- Preserve the cleaned original record rather than the unprocessed raw record.
- Before storage, remove passwords, tokens, access keys, Authorization and Cookie headers,
  and sensitive URL parameters.
- Store additional structured metadata.
- Handle malformed and incomplete records.

## 4. Event Analysis
- Search and filter events.
- Classify events by category and severity.
- Detect unusual values and behavior.
- Analyze event frequency.
- Identify recurring events.
- Analyze sequences of related events.

## 5. Detection Engine
- Create and manage detection rules.
- Define rule conditions and thresholds.
- Assign severity levels.
- Evaluate events against detection rules.
- Detect suspicious event combinations.
- Identify anomalous activity.
- Enable and disable individual rules.
- Record detection results.
- Include rules and threshold analysis in the MVP.
- Include simple behavioral deviations in the MVP.
- Treat adaptive behavioral profiles and advanced anomaly detection as V2/future development.

## 6. Event Correlation
- Group related events.
- Identify events sharing common attributes.
- Analyze event sequences and time relationships.
- Detect combinations of indicators associated with potential threats.
- Generate aggregated analysis results.
- Provide basic event and alert correlation in the MVP.
- Advanced Event Correlation is V2/future development.

## 7. Alert Management
- Display alerts and their details.
- Assign alert severity levels.
- Manage alert statuses: New, In Progress, Resolved, and False Positive.
- Assign responsible analysts.
- Link alerts to incidents.

## 8. Incident Management
- Automatically generate security incidents.
- Assign unique incident identifiers.
- Classify incidents by category and severity.
- Associate incidents with relevant events and logs.
- Manage incident statuses.
- Assign responsible users.
- Add investigation comments.
- Maintain incident history.
- Merge related incidents.
- Close incidents with investigation results.

## 9. Search and Filtering
- Provide global search functionality.
- Filter by time range, source, severity, and event category.
- Search by IP address and username.
- Search by incident identifier.
- Support sorting and pagination.

## 10. Analytics and Reporting
- Display total log and event counts.
- Provide event category statistics.
- Display detected threats and incidents.
- Analyze incident severity distribution.
- Generate source-specific statistics.
- Visualize event trends over time.
- Generate reports for selected periods.
- Export reports and analysis results in CSV format in the MVP.
- PDF export is V2/future development.

## 11. REST API
- Retrieve and manage log sources.
- Retrieve, search, and filter events.
- Access detection results.
- Retrieve and manage incidents.
- Update incident statuses.
- Access analytical data.
- Manage detection rules.
- Provide authentication and access control.
- Provide REST API submission of log data in V2/future development.

## 12. User Management and Access Control
- User authentication.
- Account management.
- Role-based access control.
- Restrict access to logs and incidents.
- Audit user actions.
- Secure API access.

## 13. System Monitoring
- Monitor component health.
- Record internal application errors.
- Track log ingestion and processing.
- Monitor background task execution.
- Track application performance.
- In the MVP, check database availability, core component health, log processing errors,
  internal application errors, and backup status.
- Advanced diagnostics and automatic recovery are future development.

---

## Implementation Priorities

**MVP — Initial Release**
- Log Sources Management
- Log Collection
- Log Processing and Normalization
- Event Analysis
- Detection Engine
- Basic Event and Alert Correlation
- Alert Management
- Incident Management
- Search and Filtering
- REST API for LogSentry management and data access
- Analytics and CSV Reporting
- Duplicate Detection and Import History
- Retention configuration
- Backup and Recovery
- Web Dashboard Notifications
- Basic Self-Diagnostics
- User Management and Access Control

**V2 — Future Development**
- REST API ingestion of external log data
- Agent-based automated log collection
- Windows Event Logs and additional sources
- Advanced Event Correlation
- Adaptive behavioral profiles and advanced anomaly detection
- Advanced Analytics and Reporting
- PDF export
- Email and Telegram notifications
- Extended System Monitoring
- Additional detection methods and integrations

The implementation priorities may be adjusted as the project evolves.