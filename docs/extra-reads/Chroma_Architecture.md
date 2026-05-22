> ## Documentation Index
> Fetch the complete documentation index at: https://docs.trychroma.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Architecture Overview

> How Chroma is structured across local, single-node, and distributed deployments.

Chroma is designed with a modular architecture that prioritizes performance and ease of use. It scales from local development to large-scale production while exposing a consistent API across deployment modes.

Chroma delegates as much as possible to durable, well-understood subsystems such as SQLite and cloud object storage, so the core system can stay focused on data management and information retrieval.

## Deployment Modes

Chroma supports three deployment modes:

* **Local**: an embedded library for prototyping and experimentation.
* **Single-Node**: a single server for small to medium workloads, typically fewer than 10 million records across a handful of collections.
* **Distributed**: a scalable multi-service deployment for large production workloads and millions of collections.

You can use [Chroma Cloud](https://www.trychroma.com/signup?utm_source=docs-architecture), which is the managed offering of distributed Chroma.

<Card title="Distributed Architecture" href="/reference/architecture/distributed">
  Learn how Chroma scales out with independent services, object storage, SSD caches, and a shared system database.
</Card>

## Chroma Data Model

Chroma's data model balances simplicity, flexibility, and scalability. It introduces a few core abstractions: **tenants**, **databases**, and **collections**.

### Collections

A **collection** is the fundamental unit of storage and querying in Chroma. Each collection contains items with:

* A unique ID
* An embedding vector
* Optional metadata
* A document

Collections are independently indexed and optimized for vector similarity, full-text search, and metadata filtering.

### Databases

Collections are grouped into **databases**, which provide a logical namespace for environments or applications.

Each database contains multiple collections, and each collection name must be unique within that database.

### Tenants

At the top level of the model is the **tenant**, which represents a user, team, or account.

Tenants provide complete isolation. Access control, quota enforcement, and billing are all scoped to the tenant level.

> ## Documentation Index
> Fetch the complete documentation index at: https://docs.trychroma.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Distributed Architecture

> How Chroma scales out with independent services, object storage, SSD caches, and a shared system database.

Distributed Chroma is designed for large-scale production workloads. Its components run as independent services so the system can scale horizontally while keeping a consistent API for clients.

## Core Components

Regardless of deployment mode, Chroma is composed of five core components. Each plays a distinct role in the system and operates over the shared [Chroma data model](#chroma-data-model).

<img className="block dark:hidden" src="https://mintcdn.com/chroma-8943dec5/2QFLJScSYa9JT1WU/images/system-diagram-light.png?fit=max&auto=format&n=2QFLJScSYa9JT1WU&q=85&s=8230cb5c91cdfb4f17336accd059d2e7" alt="Chroma system architecture" width="1469" height="684" data-path="images/system-diagram-light.png" />

<img className="hidden dark:block" src="https://mintcdn.com/chroma-8943dec5/2QFLJScSYa9JT1WU/images/system-diagram-dark.png?fit=max&auto=format&n=2QFLJScSYa9JT1WU&q=85&s=3b27d74ee4a3f1c58a6d0c38e41ab40b" alt="Chroma system architecture" width="1469" height="684" data-path="images/system-diagram-dark.png" />

### The Gateway

The gateway is the entrypoint for client traffic.

* Exposes a consistent API across all deployment modes.
* Handles authentication, rate limiting, quota management, and request validation.
* Routes requests to downstream services.

### The Log

The log is Chroma's write-ahead log.

* Records writes before they are acknowledged to clients.
* Ensures atomicity across multi-record writes.
* Provides durability and replay semantics.

### The Query Executor

The query executor is responsible for all read operations.

* Runs vector similarity, full-text, and metadata search.
* Maintains a mix of in-memory and on-disk indexes.
* Coordinates with the log to serve consistent results.

### The Compactor

The compactor periodically builds and maintains indexes.

* Reads from the log and produces updated vector, full-text, and metadata indexes.
* Writes materialized index data to storage.
* Updates the system database with metadata about new index versions.

### The System Database

The system database is Chroma's internal catalog.

* Tracks tenants, databases, collections, and their metadata.
* Stores cluster metadata in distributed deployments.
* Is backed by a SQL database.

## Runtime And Storage

In distributed mode, Chroma's components are deployed independently.

* The log and built indexes are stored in cloud object storage.
* The system catalog is backed by a SQL database.
* Services use local SSDs as caches to reduce object storage latency and cost.

This design separates compute from storage and lets Chroma scale collections and traffic without tying the whole system to a single machine.

## Read Path

<img className="block dark:hidden" src="https://mintcdn.com/chroma-8943dec5/OHTRZei6ss2glLVb/images/read-path-light.png?fit=max&auto=format&n=OHTRZei6ss2glLVb&q=85&s=cac0a618b57dc23bc15ec2387d4bcac2" alt="Chroma read path" width="984" height="678" data-path="images/read-path-light.png" />

<img className="hidden dark:block" src="https://mintcdn.com/chroma-8943dec5/OHTRZei6ss2glLVb/images/read-path-dark.png?fit=max&auto=format&n=OHTRZei6ss2glLVb&q=85&s=99899a7f7817339bd4e7a1e410b845cf" alt="Chroma read path" width="984" height="678" data-path="images/read-path-dark.png" />

<Steps>
  <Step>
    A request arrives at the gateway, where it is authenticated, checked against quota limits, rate limited, and transformed into a logical plan.
  </Step>

  <Step>
    The gateway routes the plan to the relevant query executor. In distributed Chroma, rendezvous hashing on the collection ID is used to route the query to the correct nodes and preserve cache coherence.
  </Step>

  <Step>
    The query executor transforms the logical plan into a physical plan, reads from its storage layer, and consults the log to serve a consistent result.
  </Step>

  <Step>
    The result is returned to the gateway and then to the client.
  </Step>
</Steps>

## Write Path

<img className="block dark:hidden" src="https://mintcdn.com/chroma-8943dec5/2QFLJScSYa9JT1WU/images/write-path-light.png?fit=max&auto=format&n=2QFLJScSYa9JT1WU&q=85&s=a791ab900059c0d1592050a45ea98578" alt="Chroma write path" width="1260" height="678" data-path="images/write-path-light.png" />

<img className="hidden dark:block" src="https://mintcdn.com/chroma-8943dec5/2QFLJScSYa9JT1WU/images/write-path-dark.png?fit=max&auto=format&n=2QFLJScSYa9JT1WU&q=85&s=f9dc0b3dd158e83e9f7d6d2f1cbc2e18" alt="Chroma write path" width="1260" height="678" data-path="images/write-path-dark.png" />

<Steps>
  <Step>
    A request arrives at the gateway and is transformed into a log of operations.
  </Step>

  <Step>
    The operations are forwarded to the write-ahead log for persistence.
  </Step>

  <Step>
    After the log persists the write, the gateway acknowledges the request.
  </Step>

  <Step>
    The compactor periodically reads from the log and builds new vector, full-text, and metadata index versions.
  </Step>

  <Step>
    New index versions are written to storage and registered in the system database.
  </Step>
</Steps>

## Tradeoffs

Distributed Chroma is built on object storage to provide durable, low-cost storage at large scale. Object storage can deliver very high throughput, but it also introduces a higher baseline latency than local disk.

To reduce that latency penalty, Chroma aggressively uses SSD caching. When a collection is first queried, a subset of the required data is fetched from object storage, which can add cold-start latency. As the SSD cache warms, queries can be served from local cache instead of repeatedly hitting object storage.
