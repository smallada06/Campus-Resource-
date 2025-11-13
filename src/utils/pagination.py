"""
Pagination utilities for the Campus Resource Hub application.

This module provides helper functions for paginating query results.
"""

from typing import Tuple, Dict, Any, Optional


def paginate_query(query, page: int = 1, per_page: int = 20) -> Dict[str, Any]:
    """
    Paginate a SQLAlchemy query.
    
    Args:
        query: SQLAlchemy query object
        page: Page number (1-based)
        per_page: Number of items per page
        
    Returns:
        Dictionary containing paginated results and metadata
    """
    if hasattr(query, 'paginate'):
        # Use SQLAlchemy's built-in pagination
        pagination = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return {
            'items': pagination.items,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages,
            'has_prev': pagination.has_prev,
            'has_next': pagination.has_next,
            'prev_num': pagination.prev_num,
            'next_num': pagination.next_num
        }
    else:
        # Manual pagination for lists or other iterables
        total = len(query)
        start = (page - 1) * per_page
        end = start + per_page
        items = query[start:end]
        
        pages = (total + per_page - 1) // per_page  # Ceiling division
        has_prev = page > 1
        has_next = page < pages
        prev_num = page - 1 if has_prev else None
        next_num = page + 1 if has_next else None
        
        return {
            'items': items,
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': pages,
            'has_prev': has_prev,
            'has_next': has_next,
            'prev_num': prev_num,
            'next_num': next_num
        }


def get_pagination_params(request) -> Tuple[int, int]:
    """
    Extract pagination parameters from a Flask request.
    
    Args:
        request: Flask request object
        
    Returns:
        Tuple of (page, per_page)
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # Ensure reasonable limits
    page = max(1, page)
    per_page = max(1, min(100, per_page))  # Limit to 100 items per page
    
    return page, per_page


def generate_pagination_links(pagination_data: Dict[str, Any], 
                            endpoint: str, 
                            **kwargs) -> Dict[str, Optional[str]]:
    """
    Generate pagination links for templates.
    
    Args:
        pagination_data: Result from paginate_query
        endpoint: Flask endpoint name
        **kwargs: Additional URL parameters
        
    Returns:
        Dictionary with prev_url and next_url
    """
    from flask import url_for
    
    prev_url = None
    next_url = None
    
    if pagination_data['has_prev']:
        prev_url = url_for(endpoint, page=pagination_data['prev_num'], **kwargs)
    
    if pagination_data['has_next']:
        next_url = url_for(endpoint, page=pagination_data['next_num'], **kwargs)
    
    return {
        'prev_url': prev_url,
        'next_url': next_url
    }


class PaginationHelper:
    """Helper class for pagination in templates."""
    
    def __init__(self, pagination_data: Dict[str, Any]):
        self.data = pagination_data
    
    @property
    def items(self):
        return self.data['items']
    
    @property
    def total(self):
        return self.data['total']
    
    @property
    def page(self):
        return self.data['page']
    
    @property
    def per_page(self):
        return self.data['per_page']
    
    @property
    def pages(self):
        return self.data['pages']
    
    @property
    def has_prev(self):
        return self.data['has_prev']
    
    @property
    def has_next(self):
        return self.data['has_next']
    
    @property
    def prev_num(self):
        return self.data['prev_num']
    
    @property
    def next_num(self):
        return self.data['next_num']
    
    def get_page_range(self, window_size: int = 5) -> range:
        """Get a range of page numbers around the current page."""
        start = max(1, self.page - window_size // 2)
        end = min(self.pages + 1, start + window_size)
        start = max(1, end - window_size)
        return range(start, end)
