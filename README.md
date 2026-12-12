# CDMS

Change Data Management Service for products. Webhook, polling and Excel
upload all go through one ingestion function, which records only real changes.

## Run everything

    docker compose up -d --build --wait

API docs: http://localhost:8000/docs

## Run the tests

    docker compose up -d --wait db
    docker compose exec db createdb -U cdms cdms_test   # first time only
    pytest

## Limits

No authentication, no schema migrations, one API process only, and the
"source system" is a local fake.
