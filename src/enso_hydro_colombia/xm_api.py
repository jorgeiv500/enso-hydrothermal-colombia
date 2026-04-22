from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

import pandas as pd
import requests


TYPE_TO_ENDPOINT = {
    "HourlyEntities": "hourly",
    "DailyEntities": "daily",
    "MonthlyEntities": "monthly",
    "AnnualEntities": "annual",
    "ListsEntities": "Lists",
}


def _to_iso(value: str | date | datetime) -> str:
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def _chunk_ranges(
    start_date: str | date | datetime,
    end_date: str | date | datetime,
    max_days: int,
) -> list[tuple[str, str]]:
    start = date.fromisoformat(_to_iso(start_date))
    end = date.fromisoformat(_to_iso(end_date))
    cursor = start
    ranges: list[tuple[str, str]] = []

    while cursor <= end:
        chunk_end = min(cursor + timedelta(days=max_days - 1), end)
        ranges.append((cursor.isoformat(), chunk_end.isoformat()))
        cursor = chunk_end + timedelta(days=1)

    return ranges


def _flatten_list_payload(payload: dict[str, Any]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for item in payload.get("Items", []):
        item_date = item.get("Date")
        for entity in item.get("ListEntities", []):
            row = {"date": item_date, "entity_id": entity.get("Id")}
            row.update(entity.get("Values", {}))
            rows.append(row)
    return pd.DataFrame(rows)


def _flatten_daily_payload(payload: dict[str, Any]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for item in payload.get("Items", []):
        item_date = item.get("Date")
        for entity in item.get("DailyEntities", []):
            rows.append(
                {
                    "date": item_date,
                    "entity_id": entity.get("Id"),
                    "value": entity.get("Value"),
                }
            )
    return pd.DataFrame(rows)


def _flatten_hourly_payload(payload: dict[str, Any]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for item in payload.get("Items", []):
        item_date = item.get("Date")
        for entity in item.get("HourlyEntities", []):
            row = {"date": item_date, "entity_id": entity.get("Id")}
            row.update(entity.get("Values", {}))
            rows.append(row)
    return pd.DataFrame(rows)


def _flatten_monthly_payload(payload: dict[str, Any]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for item in payload.get("Items", []):
        item_date = item.get("Date")
        for entity in item.get("MonthlyEntities", []):
            rows.append(
                {
                    "date": item_date,
                    "entity_id": entity.get("Id"),
                    "value": entity.get("Value"),
                }
            )
    return pd.DataFrame(rows)


def _flatten_annual_payload(payload: dict[str, Any]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for item in payload.get("Items", []):
        item_date = item.get("Date")
        for entity in item.get("AnnualEntities", []):
            rows.append(
                {
                    "date": item_date,
                    "entity_id": entity.get("Id"),
                    "value": entity.get("Value"),
                }
            )
    return pd.DataFrame(rows)


class XMClient:
    """Ligero cliente para la API publica oficial de XM."""

    def __init__(
        self,
        base_url: str = "https://servapibi.xm.com.co",
        timeout: tuple[int, int] = (10, 120),
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "enso-hydro-colombia/0.1 (+research pipeline)",
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )
        self._catalog: pd.DataFrame | None = None

    def _post(self, endpoint: str, body: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        response = self.session.post(url, json=body, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def fetch_metric_catalog(self, refresh: bool = False) -> pd.DataFrame:
        if self._catalog is not None and not refresh:
            return self._catalog.copy()

        payload = self._post("Lists", {"MetricId": "ListadoMetricas"})
        raw = _flatten_list_payload(payload)
        catalog = raw.drop_duplicates(
            subset=["MetricId", "MetricName", "Entity", "Type", "Url"]
        ).reset_index(drop=True)
        self._catalog = catalog
        return catalog.copy()

    def metric_info(self, metric_id: str, entity: str) -> dict[str, Any]:
        catalog = self.fetch_metric_catalog()
        subset = catalog[
            (catalog["MetricId"] == metric_id) & (catalog["Entity"] == entity)
        ].copy()
        if subset.empty:
            raise KeyError(f"No se encontro metric_id={metric_id!r} entity={entity!r}")
        return subset.iloc[0].to_dict()

    def fetch_list(
        self,
        metric_id: str,
        entity: str = "Sistema",
        filters: list[str] | None = None,
    ) -> pd.DataFrame:
        payload = self._post(
            "Lists",
            {
                "MetricId": metric_id,
                "Entity": entity,
                "Filter": filters or [],
            },
        )
        return _flatten_list_payload(payload)

    def fetch_series(
        self,
        metric_id: str,
        start_date: str | date | datetime,
        end_date: str | date | datetime,
        entity: str = "Sistema",
        filters: list[str] | None = None,
    ) -> pd.DataFrame:
        info = self.metric_info(metric_id, entity)
        entity_type = str(info["Type"])
        endpoint = TYPE_TO_ENDPOINT[entity_type]
        max_days = int(info["MaxDays"])
        frames: list[pd.DataFrame] = []

        for chunk_start, chunk_end in _chunk_ranges(start_date, end_date, max_days):
            payload = self._post(
                endpoint,
                {
                    "MetricId": metric_id,
                    "StartDate": chunk_start,
                    "EndDate": chunk_end,
                    "Entity": entity,
                    "Filter": filters or [],
                },
            )

            if entity_type == "HourlyEntities":
                frame = _flatten_hourly_payload(payload)
            elif entity_type == "DailyEntities":
                frame = _flatten_daily_payload(payload)
            elif entity_type == "MonthlyEntities":
                frame = _flatten_monthly_payload(payload)
            elif entity_type == "AnnualEntities":
                frame = _flatten_annual_payload(payload)
            else:
                raise ValueError(f"Tipo de entidad no soportado: {entity_type}")

            if not frame.empty:
                frames.append(frame)

        if not frames:
            return pd.DataFrame()

        return pd.concat(frames, ignore_index=True)
