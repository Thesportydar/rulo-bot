from __future__ import annotations

import gzip
import json
import os
from datetime import datetime

from rulo.caucion import Caucion
from rulo.models import Quote


def serialize(now: datetime, quotes: list[Quote], caucion: Caucion | None) -> bytes:
    """JSON Lines comprimido, una fila por cotización. Va todo lo que devolvieron las fuentes, sin filtrar:
    los datos rotos o de plataformas fuera de la config también sirven para analizar después."""
    at = now.isoformat(timespec="seconds")
    rows = [
        {"at": at, "source": q.source, "slug": q.slug, "pair": q.pair, "bid": q.bid, "ask": q.ask,
         "ts": q.ts.isoformat() if q.ts else None}
        for q in quotes
    ]
    if caucion:
        rows.append({"at": at, "source": "a3", "slug": "caucion", "pair": "CAUCION/ARS", "ts": caucion.last.isoformat(),
                     "days": caucion.days, "tna": caucion.tna, "tna_day": caucion.tna_day, "min": caucion.low,
                     "max": caucion.high, "amount": caucion.amount})
    return gzip.compress("".join(json.dumps(r) + "\n" for r in rows).encode())


def save(now: datetime, quotes: list[Quote], caucion: Caucion | None) -> None:
    """Un objeto por corrida en S3. Sin RULO_HISTORY_BUCKET (uso local) no hace nada."""
    bucket = os.environ.get("RULO_HISTORY_BUCKET")
    if not bucket or not (quotes or caucion):
        return
    import boto3  # disponible en el runtime de Lambda

    key = f"quotes/dt={now:%Y-%m-%d}/{now:%H%M%S}.jsonl.gz"
    boto3.client("s3").put_object(Bucket=bucket, Key=key, Body=serialize(now, quotes, caucion))
