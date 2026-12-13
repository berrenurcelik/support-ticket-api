# Architektur der Support Ticket API

## Systemübersicht

FastAPI läuft lokal auf dem Mac. PostgreSQL läuft in Docker. Die
Datenbankdateien liegen im Docker-Volume `postgres_data`. Tickets bleiben
dadurch nach einem Neustart der API abrufbar.

```mermaid
flowchart TD
    Client["Client"] --> Router["FastAPI-Router"]
    Router --> Service["TicketService"]
    Service --> Store["PostgresTicketStore"]
    Service -->|"bei Klassifizierung"| LLM["LLMClient"]
    Store -->|"liest und schreibt TicketORM-Objekte"| Session["SQLAlchemy-Session"]
    Session -->|"führt SQL aus"| DB["PostgreSQL in Docker"]
    DB -->|"speichert Datenbankdateien"| Volume["Docker-Volume postgres_data"]
```

Bei `POST /tickets` prüft FastAPI die Anfrage anhand von `TicketCreate`.
Der `TicketService` gibt die Eingabe an den Store weiter. Der Store
erstellt ein `TicketORM`-Objekt und speichert es über die
SQLAlchemy-Session. Die API gibt das Ticket mit seiner ID zurück.

Bei `POST /tickets/{id}/classify` lädt der Service das Ticket, ruft den
`LLMClient` auf und speichert Kategorie, Priorität und Zusammenfassung
über den Store.

Die API-Tests verwenden einen eigenen `TicketService` mit
`InMemoryTicketStore` und `FakeLLMClient`. So können sie die API ohne
laufende Datenbank und ohne echtes KI-Modell prüfen.

## Architekturentwicklung

### PostgreSQL-Anbindung

- FastAPI stellt über `get_db_session()` für jede Ticket-Anfrage eine
  SQLAlchemy-Session bereit.
- `PostgresTicketStore` verwendet diese Session zum Anlegen, Abrufen,
  Filtern und Aktualisieren von Tickets.
- **Geprüft:** Das Ticket `Neustart-Test` wurde per API angelegt. Nach
  einem Neustart der API lieferte `GET /tickets/1` dasselbe Ticket mit
  dem ursprünglichen Erstellungszeitpunkt zurück.