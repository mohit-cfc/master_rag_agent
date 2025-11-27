"""
Authorization system for Master RAG Agent

Implements role-based access control (RBAC) for tools.
Roles are injected via environment variables for local testing.

All permission definitions are centralized in config.py
Users can customize roles and permissions by editing config.py
"""

import os
import functools
from typing import Dict, Optional
from google.adk.tools.tool_context import ToolContext

# Import permissions from centralized config
from .config import ROLE_PERMISSIONS, PERMISSIONS


def get_default_user_context() -> Dict[str, str]:
    """
    Get user context from environment variables.
    Used for local testing with ADK web.
    
    Environment variables:
        USER_ROLE: 'user' or 'admin' (default: 'user')
        USER_ID: User identifier (default: 'test_user')
        USER_EMAIL: User email (optional)
    
    Returns:
        dict: User context with role, id, and email
    """
    return {
        'user_role': os.getenv('USER_ROLE', 'user').lower(),
        'user_id': os.getenv('USER_ID', 'test_user'),
        'user_email': os.getenv('USER_EMAIL', 'test@example.com'),
    }


def initialize_user_context(tool_context: ToolContext) -> None:
    """
    Initialize user context in tool_context.state if not already set.
    
    This is called at the start of tool execution to ensure
    user context is available.
    
    Args:
        tool_context: The tool context to initialize
    """
    if 'user_role' not in tool_context.state:
        user_context = get_default_user_context()
        tool_context.state.update(user_context)


def check_permission(
    permission: str,
    tool_context: ToolContext
) -> Dict[str, any]:
    """
    Check if the current user has the required permission.
    
    Args:
        permission: Permission to check (e.g., 'corpus.create')
        tool_context: Tool context containing user information
    
    Returns:
        dict: Authorization result with 'authorized' boolean and optional 'message'
    """
    # Ensure user context is initialized
    initialize_user_context(tool_context)
    
    # Get user role
    user_role = tool_context.state.get('user_role', 'user')
    user_id = tool_context.state.get('user_id', 'unknown')
    
    # Validate role
    if user_role not in ROLE_PERMISSIONS:
        return {
            'authorized': False,
            'user_role': user_role,
            'user_id': user_id,
            'permission': permission,
            'message': f"Invalid role '{user_role}'. Valid roles: {list(ROLE_PERMISSIONS.keys())}"
        }
    
    # Check permission
    has_permission = ROLE_PERMISSIONS[user_role].get(permission, False)
    
    if not has_permission:
        return {
            'authorized': False,
            'user_role': user_role,
            'user_id': user_id,
            'permission': permission,
            'message': (
                f"Permission denied. User '{user_id}' with role '{user_role}' "
                f"does not have permission '{permission}'."
            )
        }
    
    return {
        'authorized': True,
        'user_role': user_role,
        'user_id': user_id,
        'permission': permission,
    }


def require_permission(permission: str):
    """
    Decorator to enforce permission requirements on tool functions.
    
    Usage:
        @require_permission('corpus.create')
        def create_corpus(corpus_name: str, tool_context: ToolContext):
            # Tool implementation
            pass
    
    Args:
        permission: The permission required to execute the tool
    
    Returns:
        Decorator function
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Extract tool_context from kwargs (ADK injects it)
            tool_context = kwargs.get('tool_context')
            
            # If not in kwargs, check positional args
            if not tool_context:
                for arg in args:
                    if isinstance(arg, ToolContext):
                        tool_context = arg
                        break
            
            # If still not found, create a minimal context for authorization
            # This handles edge cases where tool_context might not be injected
            if not tool_context:
                # Create a temporary tool context for authorization check
                from google.adk.tools.tool_context import ToolContext as TC
                tool_context = TC(state={})
                kwargs['tool_context'] = tool_context
            
            # Check authorization
            auth_result = check_permission(permission, tool_context)
            
            if not auth_result['authorized']:
                # Return permission denied error
                return {
                    'status': 'error',
                    'error_type': 'permission_denied',
                    'message': auth_result['message'],
                    'user_id': auth_result['user_id'],
                    'user_role': auth_result['user_role'],
                    'required_permission': permission,
                }
            
            # Log the authorized action
            print(f"✓ Authorized: {auth_result['user_id']} ({auth_result['user_role']}) → {func.__name__}")
            
            # Execute the original function with all original arguments
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


def get_user_info(tool_context: ToolContext) -> Dict[str, str]:
    """
    Get current user information from tool context.
    
    Args:
        tool_context: Tool context
    
    Returns:
        dict: User information (role, id, email)
    """
    initialize_user_context(tool_context)
    
    return {
        'user_role': tool_context.state.get('user_role', 'user'),
        'user_id': tool_context.state.get('user_id', 'unknown'),
        'user_email': tool_context.state.get('user_email', 'unknown'),
    }


def can_user_perform(action: str, tool_context: ToolContext) -> bool:
    """
    Quick check if user can perform an action.
    
    Args:
        action: Permission to check
        tool_context: Tool context
    
    Returns:
        bool: True if user has permission
    """
    result = check_permission(action, tool_context)
    return result['authorized']

