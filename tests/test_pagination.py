from src.utils import pagination


def test_paginate_query_list_basic():
    items = list(range(1, 51))
    data = pagination.paginate_query(items, page=2, per_page=10)
    assert data['page'] == 2
    assert data['per_page'] == 10
    assert data['total'] == 50
    assert data['items'] == list(range(11, 21))
    assert data['pages'] == 5
    assert data['has_prev'] is True
    assert data['has_next'] is True


def test_pagination_helper_get_page_range_edges():
    items = list(range(1, 23))
    data = pagination.paginate_query(items, page=1, per_page=5)
    helper = pagination.PaginationHelper(data)
    # default window_size=5 should include pages 1..5
    pr = list(helper.get_page_range())
    assert pr[0] == 1
    assert len(pr) <= 5


def test_paginate_single_page():
    items = [1, 2, 3]
    data = pagination.paginate_query(items, page=1, per_page=10)
    assert data['pages'] == 1
    assert data['has_prev'] is False
    assert data['has_next'] is False
