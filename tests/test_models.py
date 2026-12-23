"""Test the models."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from aresponses import ResponsesMockServer
from syrupy.assertion import SnapshotAssertion

from dresden import DisabledParking

from . import load_fixtures

if TYPE_CHECKING:
    from dresden import ODPDresden


async def test_all_parking_spaces(
    aresponses: ResponsesMockServer,
    snapshot: SnapshotAssertion,
    odp_dresden_client: ODPDresden,
) -> None:
    """Test all parking spaces function."""
    aresponses.add(
        "kommisdd.dresden.de",
        "/net4/public/ogcapi/collections/L1113/items",
        "GET",
        aresponses.Response(
            status=200,
            headers={"Content-Type": "application/geo+json"},
            text=load_fixtures("disabled_parking.geojson"),
        ),
    )
    spaces: list[DisabledParking] = await odp_dresden_client.disabled_parkings()
    assert spaces == snapshot


@pytest.mark.parametrize(
    ("stamp", "hours"), [("15.01.2025 12:00:00", 1), ("15.07.2025 12:00:00", 2)]
)
def test_parking_local_time(stamp: str, hours: int) -> None:
    """Dresden timestamps follow Berlin winter and summer time."""
    space = DisabledParking.from_dict(
        {
            "id": 1,
            "properties": {"kks_mdd": stamp},
            "geometry": {"coordinates": [13.7, 51.0]},
        }
    )
    assert space.created_at is not None
    assert space.created_at.utcoffset() == timedelta(hours=hours)
