# LogSentry — Sources Application

**Version:** 1.0  
**Status:** Initial Application Design

## 1. Purpose

The `sources` application is responsible for managing the data sources from which LogSentry receives information and the data streams provided by those sources.

It maintains source metadata, classifications, configurations, supported data formats, and relationships with monitored assets.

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
- Associating data sources with monitored assets.
- Enabling, disabling, updating, and removing source and stream configurations.
- Providing source and stream information to other LogSentry components.
- Maintaining source and stream operational metadata where required.

## 3. Out of Scope

The following responsibilities belong to other LogSentry components:

- Receiving uploaded log files or external data payloads.
- Reading files from external systems.
- Receiving data through REST API ingestion.
- Collecting data through external Agents.
- Validating individual incoming records.
- Parsing and normalizing records.
- Removing sensitive information from incoming records.
- Detecting duplicate records.
- Storing raw records and normalized events.
- Running detection rules.
- Correlating events and alerts.
- Creating and managing security alerts.
- Managing security incidents.
- Sending notifications.

The `sources` application may provide metadata required by these components, but it does not implement their processing logic.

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

Data Domain, Data Category, and Data Type provide an additional classification dimension. Their exact relationships with streams and events will be defined separately.

These relationships describe domain concepts, not a finalized database schema.

## 7. Data Source and Data Stream Lifecycle

The application should support the management lifecycle of sources and streams.

Initial lifecycle capabilities:

- Create a source or stream.
- View source and stream details.
- Update metadata and configuration.
- Enable or disable a source or stream.
- Remove a source or stream when permitted.
- View associated assets.
- View source and stream classifications.

Archiving a Data Source automatically archives all of its associated Data Streams.
Data Streams that are already archived remain unchanged.

The application should distinguish between disabling a source and deleting it.

Deleting source metadata must not automatically delete previously collected raw records, normalized events, alerts, or incidents.

Historical data retention and deletion are handled by the corresponding storage and retention components.

The exact deletion policy and referential behavior will be defined during database design.

## 8. Interaction with Other Components

### 8.1. Data Ingestion

Data Ingestion uses source and stream configuration to identify the origin and context of incoming data.

Data Ingestion is responsible for receiving the actual data.

### 8.2. Event Processing

Event Processing uses source and stream metadata to determine the context of incoming records and select appropriate processing mechanisms.

Parsing and normalization remain outside `sources`.

### 8.3. Data Storage

Data Storage maintains raw records, normalized events, and their relationships to source and stream identifiers where required.

The `sources` application does not store incoming record contents.

### 8.4. Detection Engine

Detection Engine analyzes normalized events.

It may use source, stream, and asset metadata as contextual information when evaluating suspicious activity.

### 8.5. Web Dashboard

The Web Dashboard provides the user interface for managing sources and streams.

It allows authorized users to register, configure, inspect, enable, disable, and remove source configurations.

## 9. Architectural Principles

The `sources` application follows these principles:

- Separation of source metadata from incoming data contents.
- Separation of source classification from stream classification.
- Reusable and extensible classification catalogs.
- Independence of data formats from source types.
- Support for multiple streams per source.
- Support for multiple sources associated with one Asset.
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

The application should provide the metadata and configuration needed to associate uploaded data with the appropriate source and stream.

REST API ingestion and Agent-based collection are future capabilities.

The classification structure should allow additional source and stream types to be introduced without redesigning the core application.

## 11. Implementation Notes

This document defines the application responsibility and domain concepts.

It does not prescribe:
- the final Django model structure;
- exact database tables;
- exact foreign key and many-to-many implementations;
- parsing algorithms;
- ingestion protocols;
- file storage mechanisms;
- API endpoint design.

These details will be defined during the database and application design stages.

The implementation should preserve the separation of responsibilities described in this document.
