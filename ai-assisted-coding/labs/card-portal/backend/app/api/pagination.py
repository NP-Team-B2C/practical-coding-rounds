"""Page-number pagination helpers shared by list endpoints. Pages are numbered from 1."""
import math


def offset_for(page: int, page_size: int) -> int:
    return (page - 1) * page_size


def total_pages(total: int, page_size: int) -> int:
    """Number of pages needed to show `total` rows. An empty list still has one (empty) page."""
    return max(1, math.ceil(total / page_size))
