# Financial Transaction Aggregator

Financial transaction aggregation system with real-time ingestion, normalisation, categorisation, and analytics.

## Architecture

The system is design to follow a loosely coupled pipeline approach.

The transactions are ingested via an API. After they have been ingested, a celery task is started to do the normalisation.
When the normalisation is completed, a task to do the categorisation is started. Once the categorisation is completed, the data can is now available via
the analytics API.

Below is the flow of events:
```
Ingestion API → Celery (Normalise) → Celery (Categorise) → Analytics API
```

### Domains
1. **Ingestion**: Receives raw transactions from multiple sources
2. **Normalisation**: Standardises data formats into a common transaction structure
3. **Categorisation**: Classifies transactions by applying set rules
4. **Analytics**: Provides insights and reporting

## Features

- Real-time transaction ingestion
- Async background processing with Celery for normalisation and categorisation
- Analytics API
- API key authentication
- Docker deployment

## Running the application

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional for dev)

All the commands below are to be run withing the project root
### Installation

1. Install dependencies
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Set up environment
```bash
cp .env.example .env
```

3. Run database migrations
```bash
alembic upgrade head
```

4. Start services

These should be run in different terminals

Start the main application for ingestion and analytics
```bash
uvicorn app.main:app --reload
```

Start the normalisation worker
```bash
celery -A app.shared.tasks worker -Q normalisation --loglevel=info
```

Start the categorisation worker
```bash
celery -A app.shared.tasks worker -Q categorisation --loglevel=info
```

### Using Docker

```bash
cd docker
docker-compose up -d
```

## API Usage

### Ingest Transaction

```bash
curl -X POST http://localhost:8000/api/v1/ingestion/ingest \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: test_key_12345" \\
  -d '{
    "source_type": "credit_card",
    "source_id": "card-123",
    "external_id": "txn-001",
    "raw_data": {
      "posted_date": "2025-11-18",
      "amount": 150.00,
      "merchant": "Amazon"
    }
  }'
```

### Get Analytics

```bash
# Spending by category
curl http://localhost:8000/api/v1/analytics/spending-by-category?days=30 \\
  -H "X-API-Key: test_key_12345"

# Spending by source
curl http://localhost:8000/api/v1/analytics/spending-by-source?days=30 \\
  -H "X-API-Key: test_key_12345"

# Monthly summary
curl http://localhost:8000/api/v1/analytics/monthly-summary?months=6 \\
  -H "X-API-Key: test_key_12345"
```


## Docs
To enabled docs, makre sure DEBUG=True in .env so docs can be generated

API docs: http://localhost:8000/api/docs

## Development
Install dev dependancies

```bash
pip install -r requirements-dev.txt
```
### Testing

Added tests for ingestion. Before going to production, need to add tests for normalisation, categorisation, and analytics.

```bash
python -m pytest tests
```

### Code Quality
Auto-Fix Issues (Format & Sort Imports)

```bash
ruff check app --fix && ruff check --select I --fix app
```

## Production Deployment

### Environment Variables

Set these in your production environment:

```bash
ENVIRONMENT=production
DATABASE_URL=postgresql://user:pass@host:5432/db
REDIS_URL=redis://host:6379/0
SECRET_KEY=<generate-secure-key>
SENTRY_DSN=<your-sentry-dsn>
CORS_ORIGINS=https://yourdomain.com
```

### Security Checklist

- [ ] Change SECRET_KEY to secure random string (32+ characters)
- [ ] Generate unique API keys for each client
- [ ] Enable HTTPS/TLS
- [ ] Configure CORS for app domains only
- [ ] Configure rate limiting

### Monitoring

- Prometheus metrics: `http://localhost:9090`
- Health check: `http://localhost:8000/health`
- API docs: `http://localhost:8000/api/docs`

## Adding New Sources

So if you want to add a new source you just create a parser function and add it to EXTRACTORS
1. Create extractor in `app/normalization/extractors.py`:

```python
def extract_new_source(raw_data: dict) -> dict:
    return {
        'date': datetime.fromisoformat(raw_data['date']),
        'amount': float(raw_data['amount']),
        'description': raw_data.get('description', ''),
        'merchant': raw_data.get('merchant', 'Unknown')
    }

# Register it
EXTRACTORS['new_source'] = extract_new_source
```
