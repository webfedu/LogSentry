# LogSentry — Non-Functional Requirements

## 1. Performance
- Ensure efficient log ingestion and storage.
- Support batch processing of log entries.
- Use optimized database queries and indexing.
- Provide efficient search and filtering.
- Execute resource-intensive operations in the background.
- Prevent long-running processing tasks from blocking API requests.

## 2. Security
- Implement user authentication.
- Provide Role-Based Access Control (RBAC).
- Enforce authorization checks for protected resources.
- Protect API endpoints against unauthorized access.
- Store passwords and secrets securely.
- Validate and sanitize incoming data.
- Before storage, remove passwords, tokens, access keys, sensitive HTTP headers
  such as Authorization and Cookie, and sensitive URL parameters from Raw Logs.
- Store cleaned original records, not unprocessed Raw Logs.
- Protect against SQL injection and common web vulnerabilities.
- Enforce HTTPS in production environments.
- Prevent sensitive information leakage through application logs and error messages.
- Maintain audit logs of important user actions.

## 3. Reliability
- Maintain data integrity.
- Handle ingestion and parsing errors without terminating the entire application.
- Prevent individual record processing failures from causing data loss.
- Handle repeated requests consistently.
- Use database transactions where atomicity is required.
- Support recovery from application failures.
- MVP backup and recovery includes automatic PostgreSQL backups, manual backup creation,
  separate storage of backups, a documented recovery procedure, and recovery verification.
- Concrete RTO, RPO, backup frequency, and the complete Disaster Recovery procedure are defined later.
- Record errors and critical system events.

## 4. Scalability
- Support an increasing number of log sources.
- Allow integration of additional log formats.
- Enable extension of threat detection capabilities.
- Support horizontal scaling of individual components.
- Provide the architectural foundation for message queues.
- Allow resource-intensive processes to be moved into independent services.

## 5. Modularity and Extensibility
- Separate responsibilities across functional modules.
- Enable independent component testing.
- Support additional log parsers.
- Allow new detection rules without modifying the core detection engine.
- Keep the Detection Engine independent of Django Views and HTTP interfaces.
- Define clear contracts between components.
- Avoid duplicated business logic.

## 6. Testability
- Cover core business logic with unit tests.
- Test API endpoints and component integration.
- Verify parsing across supported log formats.
- Test detection rules against controlled datasets.
- Validate edge cases and malformed input.
- Test authentication and authorization mechanisms.
- Integrate automated testing into the development workflow.
- Ensure reproducible test results.

## 7. Maintainability
- Follow consistent coding standards.
- Use clear and consistent naming conventions.
- Maintain separation of responsibilities between classes and functions.
- Document complex algorithms and architectural decisions.
- Use centralized configuration management.
- Keep secrets out of source code.
- Manage and control dependency versions.
- Use Git for version control.

## 8. Data Integrity
- Preserve cleaned original log messages. Before storage, remove passwords, tokens, access keys,
  sensitive HTTP headers, and sensitive URL parameters.
- Separate raw data from normalized data.
- Maintain timestamps and source information.
- Enforce database integrity constraints.
- Prevent uncontrolled record duplication.
- Preserve relationships between logs, detection events, and incidents.
- Define data retention and archival policies.
- Configure retention periods for Raw Logs, Events, Alerts, and Incidents in the MVP.
- Specific periods are defined later.
- Do not automatically delete incidents that are under investigation.

## 9. Observability
- Maintain structured application logs.
- Record errors and exceptions.
- Track ingested and processed log volumes.
- Monitor background task execution.
- Measure the execution time of key operations.
- Expose the health status of core components.
- Provide diagnostic information for troubleshooting.

## 10. Portability and Deployment
- Support separate Development and Production configurations.
- Use environment variables for application configuration.
- Support Docker-based deployment.
- Document installation and startup procedures.
- Manage database schema changes through migrations.
- Avoid dependencies on operating-system-specific absolute paths.

---

## Implementation Priorities

**MVP — Initial Release**
- Basic security controls.
- Core performance requirements.
- Data integrity.
- Duplicate Detection and Import History.
- Retention configuration for Raw Logs, Events, Alerts, and Incidents.
- Automatic and manual PostgreSQL backup with documented recovery verification.
- Basic Self-Diagnostics.
- Error handling and reliability.
- Modular architecture.
- Unit and integration testing.
- Maintainable code structure.
- Basic observability.
- Development and production configurations.

**V2 — Future Improvements**
- Advanced performance optimization.
- Horizontal scalability.
- Message queue integration.
- Advanced monitoring and observability.
- Extended deployment and recovery capabilities.
- Advanced data retention and archival mechanisms.

Non-functional requirements should be validated through automated tests, code reviews, monitoring, and documented acceptance criteria wherever applicable.