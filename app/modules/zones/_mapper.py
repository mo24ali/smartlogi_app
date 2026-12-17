from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneListResponse, ZoneResponse


def to_zone_response(zone: Zone) -> ZoneResponse:
    return ZoneResponse(
        id=zone.id,
        nom=zone.nom,
        code_postal=zone.code_postal,
    )

def to_zone_list_response(
    zones: list[Zone],
    total: int,
    page: int,
    size: int,
) -> ZoneListResponse:
    pages = (total + size - 1) // size if total > 0 else 0
    return ZoneListResponse(
        items=[to_zone_response(zone) for zone in zones],
        total=total,
        page=page,
        size=size,
        pages=pages,
    )