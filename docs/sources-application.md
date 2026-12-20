# LogSentry — Sources Application

**Version:** 1.3  
**Status:** Architecture approved for MVP

## 1. Purpose

The `sources` application is responsible for managing the data sources from which LogSentry receives information and the data streams provided by those sources.

It maintains source metadata, classifications, configurations, supported data formats, priorities, and relationships with monitored assets.

The application provides a centralized registry of configured data sources and their streams.

It does not process or analyze incoming data records.

## 2. Responsibilities

The `sources` application is responsible for:

- Registering data sources.
- Maintaining source metadata and configuration.
- Classifying data sources by type.
- Registering and managing data streams belonging to sources.
- Classifying data streams by type.
- Maintaining information about supported data formats.
- Managing DataSource and DataStream priorities.
- Determining the effective priority of each DataStream.
- Providing source, stream, and effective-priority information to other LogSentry components.
- Associating data sources with monitored assets.
- Enabling, disabling, archiving, and updating source and stream configurations.

Other applications consume source and stream metadata. They do not define or independently maintain source and stream priorities.

## 3. Out of Scope

The following responsibilities belong to other LogSentry components:

- Receiving uploaded log files or external data payloads.
- Reading files from external systems.
- Receiving data through REST API ingestion.
- Collecting data through external Agents.
- Validating individual incoming records.
- Parsing and normalizing records.
- Removing sensitive information from uploaded files or incoming records.
- Detecting duplicate files or records.
- Storing raw records and normalized events.
- Running detection rules.
- Correlating events and alerts.
- Creating and managing security alerts.
- Managing security incidents.
- Sending notifications.

The `sources` application may provide metadata required by these components, but it does not implement their ingestion or processing logic.

## 4. Domain Concepts

### 4.1. Data Source

A Data Source is a system, service, application, or integration from which LogSentry receives information.

Examples:
- Linux system logging;
- Nginx;
- Apache;
- Django application;
- PostgreSQL;
- Windows Event Logs;
- Firewall;
- Cloud security service.

A Data Source represents a logical information producer or integration, not necessarily a physical device.

One Asset may have multiple Data Sources.

One Data Source may provide information associated with multiple Assets.

#### Priority

Each DataSource has a required priority.

Allowed values:
- `NORMAL`
- `HIGH`
- `CRITICAL`

The priority represents the operational importance assigned to the data source. It is used by other components when deciding which uploads, processing tasks, and storage movement tasks receive priority.

The `sources` application owns this value.

### 4.2. Data Source Type

A Data Source Type classifies the kind of system, service, or integration represented by a Data Source.

Examples:
- Linux;
- Windows;
- Nginx;
- Apache;
- Django;
- PostgreSQL;
- Firewall;
- Cloud Service.

Data Source Types are reusable classifications. Multiple Data Sources may have the same type.

### 4.3. Data Stream

A Data Stream represents a specific configured stream of information provided by a Data Source.

Examples:
- `/var/log/auth.log`;
- `/var/log/syslog`;
- Nginx access log;
- Nginx error log;
- Django application error log.

A Data Source may provide multiple Data Streams.

A Data Stream contains configuration and identification information about the stream. It does not represent the actual incoming records.

#### Priority

A DataStream may define its own priority.

The DataStream priority is optional.

Priority resolution:
- If a DataStream priority is explicitly set, its own value is the effective priority.
- If a DataStream priority is not set, it inherits the priority of its parent DataSource.

The effective priority is determined by the `sources` application and provided to other components.

Allowed values when explicitly set:
- `NORMAL`
- `HIGH`
- `CRITICAL`

Changing the DataSource priority affects streams that inherit their priority. It does not override an explicitly configured DataStream priority.

### 4.4. Data Stream Type

A Data Stream Type classifies the purpose or nature of a data stream.

Examples:
- System Events;
- Authentication Events;
- Access Logs;
- Error Logs;
- Audit Events;
- Network Security Events;
- System Telemetry.

Data Stream Types are independent reusable classifications.

The same Data Stream Type may be used by streams belonging to different Data Sources and Data Source Types.

### 4.5. Data Format

A Data Format describes the representation or encoding structure of incoming data.

Examples:
- Syslog;
- JSON;
- CSV;
- Nginx Combined Log Format;
- Apache Common Log Format;
- Plain Text.

Data Format is independent of Data Source and Data Stream Type.

Different sources may use the same format, and one source may provide streams in different formats.

The actual parsing implementation belongs to the Event Processing component.

### 4.6. Data Domain, Data Category, and Data Type

These concepts provide a broader classification of the information handled by LogSentry.

**Data Domain** represents a broad information area.

Examples:
- System;
- Security;
- Network;
- Application;
- Infrastructure.

**Data Category** represents a more specific group within a domain.

Examples:
- Authentication;
- Web Server;
- Database;
- Audit;
- Network Security.

**Data Type** represents a more specific kind of information.

Examples:
- SSH Authentication Events;
- HTTP Access Records;
- Database Authentication Events;
- Firewall Events.

These classifications describe the information itself, rather than the physical or logical source that produces it.

Their exact hierarchy and database representation remain subject to further design.

They should not be confused with Data Source Type or Data Stream Type.

## 5. Asset Relationship

An Asset represents an IT resource that LogSentry monitors or protects.

Examples:
- Physical server;
- Virtual machine;
- Network device;
- Database server;
- Web application;
- Cloud resource.

Asset and Data Source are separate domain concepts.

A Data Source describes where information comes from.

An Asset describes the resource to which that information relates.

The conceptual relationship supports:
- One Asset associated with multiple Data Sources.
- One Data Source associated with multiple Assets.

This allows centralized services and integrations to provide information about multiple assets.

The `sources` application may maintain associations with Assets, but Asset ownership and its final application/module placement are not defined by this document.

A dedicated Asset Management application is not assumed at this stage.

## 6. Conceptual Relationships

The initial conceptual structure is:

- One Data Source Type may classify multiple Data Sources.
- One Data Source may provide multiple Data Streams.
- One Data Stream Type may classify multiple Data Streams.
- One Data Format may be used by multiple Data Streams.
- One Data Source may be associated with multiple Assets.
- One Asset may be associated with multiple Data Sources.
- Each DataSource has one required priority.
- Each DataStream may have an optional priority override; otherwise, it inherits its parent DataSource priority.

Data Domain, Data Category, and Data Type provide an additional classification dimension. Their exact relationships with streams and events will be defined separately.

These relationships describe domain concepts, not a finalized database schema.

## 7. Data Source and Data Stream Lifecycle

The application supports the management lifecycle of sources and streams.

Both `DataSource.status` and `DataStream.status` use the following exact values:

| Status | Meaning |
|---|---|
| `ACTIVE` | The source or stream is enabled and may be used for new imports, subject to the other admission rules. |
| `DISABLED` | The source or stream is administratively disabled; new imports are not accepted. Existing imports and stored files are retained. |
| `ARCHIVED` | The source or stream is retired from active use; new imports are not accepted. Existing files are handled by the imports application's archival and evidence-movement rules. |

The default status for a newly created DataSource or DataStream is `ACTIVE`.

Initial lifecycle capabilities:

- Create a source or stream.
- View source and stream details.
- Update metadata and configuration.
- Set and update DataSource priority.
- Set, update, or clear a DataStream priority override.
- View the effective DataStream priority.
- Enable or disable a source or stream.
- Archive a source or stream.
- View associated assets.
- View source and stream classifications.

Archiving a DataSource automatically archives all of its associated DataStreams. DataStreams that are already archived remain unchanged.

Disabling a DataSource does not automatically archive or disable its DataStreams and does not change their individual statuses. However, a `DISABLED` DataSource makes all of its child DataStreams unavailable for new imports, regardless of each stream's own status.

When the DataSource returns to `ACTIVE`, only child DataStreams whose own status is `ACTIVE` become available for new imports. Child DataStreams with status `DISABLED` or `ARCHIVED` remain unavailable.

Disabling an individual DataStream makes only that stream unavailable for new imports; it does not affect its parent DataSource or sibling streams.

The application distinguishes between disabling, archiving, and deleting source metadata.

Source or stream metadata referenced by imports or historical data must not be physically deleted while doing so would violate referential integrity. Historical data retention and deletion are handled by the corresponding storage and retention components.

## 8. Interaction with Other Components

### 8.1. Imports

The `imports` application uses both DataSource and DataStream status to determine whether an upload may be accepted. A `DISABLED` or `ARCHIVED` DataSource blocks uploads through all of its DataStreams without changing their individual statuses. After reactivation of the DataSource, only DataStreams with status `ACTIVE` are available.

It obtains the effective priority from the associated DataStream.

The `imports` application uses that priority for:
- upload admission under Hot Storage capacity thresholds;
- processing queue ordering;
- storage movement queue ordering.

The `imports` application does not define or store source and stream priorities.

### 8.2. Data Ingestion

Data Ingestion uses source and stream configuration to identify the origin and context of incoming data.

Data Ingestion is responsible for receiving the actual data.

### 8.3. Event Processing

Event Processing uses source and stream metadata to determine the context of incoming records and select appropriate processing mechanisms.

Parsing and normalization remain outside `sources`.

### 8.4. Data Storage

Data Storage maintains raw records, normalized events, and their relationships to source and stream identifiers where required.

The `sources` application does not store incoming record contents.

### 8.5. Detection Engine

Detection Engine analyzes normalized events.

It may use source, stream, and asset metadata as contextual information when evaluating suspicious activity.

### 8.6. Web Dashboard

The Web Dashboard provides the user interface for managing sources and streams.

It allows authorized users to register, configure, inspect, enable, disable, archive, and manage priorities for source configurations.

## 9. Architectural Principles

The `sources` application follows these principles:

- Separation of source metadata from incoming data contents.
- Separation of source classification from stream classification.
- Reusable and extensible classification catalogs.
- Independence of data formats from source types.
- Support for multiple streams per source.
- Support for multiple sources associated with one Asset.
- Centralized ownership of DataSource and DataStream priorities.
- Explicit DataStream priority overrides with inheritance from DataSource when unset.
- Other applications consume effective priorities rather than duplicating priority rules.
- No direct responsibility for event processing or security analysis.
- No automatic modification or control of monitored external systems.
- Avoidance of unnecessary dependencies on other applications.

## 10. Initial MVP Scope

The initial implementation should support the source types required by the MVP:

- Linux systems;
- Nginx;
- Apache;
- Django applications.

The initial ingestion method is manual File Upload through the Web Dashboard.

The application provides the metadata, status, format, and effective-priority information needed to associate uploaded data with the appropriate source and stream.

REST API ingestion and Agent-based collection are future capabilities.

The classification structure should allow additional source and stream types to be introduced without redesigning the core application.

## 11. Implementation Notes

This document defines application responsibility and domain concepts.

It does not prescribe:
- the final Django model structure;
- exact database tables;
- exact foreign key and many-to-many implementations;
- parsing algorithms;
- ingestion protocols;
- file storage mechanisms;
- API endpoint design.

The implementation should preserve the separation of responsibilities described in this document.

The priority fields should be implemented in the `sources` application:
- DataSource priority is required.
- DataStream priority is optional.
- Effective DataStream priority is its own value when set, otherwise its parent DataSource priority.

The exact database representation and validation details will be defined during application implementation.