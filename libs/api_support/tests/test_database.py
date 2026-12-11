from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from api_support.database import get_or_404

pytestmark = pytest.mark.anyio


async def test_lookup_returns_record_or_http_not_found():
    class Record:
        pass

    record = Record()
    session = AsyncMock(spec=AsyncSession)
    session.get.return_value = record
    assert await get_or_404(session, Record, 12) is record
    session.get.assert_awaited_once_with(Record, 12)
    session.get.return_value = None
    with pytest.raises(HTTPException) as exc:
        await get_or_404(session, Record, 13)
    assert exc.value.status_code == 404
