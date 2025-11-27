# Authorization System

## Overview

The Master RAG Agent now includes role-based access control (RBAC) to restrict certain operations based on user roles.

## Roles

### User Role (`user`)
**Permissions:**
- ✅ `document.query` - Query documents for information (ONLY allowed operation)
- ❌ `corpus.list` - Cannot list corpora
- ❌ `corpus.create` - Cannot create corpora
- ❌ `corpus.delete` - Cannot delete corpora
- ❌ `document.add` - Cannot add documents
- ❌ `document.delete` - Cannot delete documents

**Use case**: Query-only access for regular users who only need to retrieve information from specific corpora (must know corpus name)

### Admin Role (`admin`)
**Permissions:**
- ✅ All permissions enabled
- Full access to all corpus and document operations

**Use case**: Administrative users who manage corpora and documents

## Configuration

Authorization is configured via environment variables for local testing:

```bash
# Environment Variables
USER_ROLE=user|admin    # User's role (default: user)
USER_ID=username        # User identifier (default: test_user)
USER_EMAIL=email@com    # User email (optional)
```

## Testing Locally with ADK Web

### Test as Regular User (Read-Only)

```bash
# Terminal 1 - User role
cd /Users/mohit.santosh/Downloads/adk-rag-agent-main
export USER_ROLE=user
export USER_ID=john_doe
export USER_EMAIL=john@company.com
adk web master_rag_agent

# Access: http://localhost:8000
```

**What you can do:**
- ✅ Query documents: "What information is available about X?" (if you know the corpus name)
- ❌ List corpora: Will get "Permission denied" error
- ❌ Create corpus: Will get "Permission denied" error
- ❌ Delete operations: Will get "Permission denied" error

**Note**: Users must know the corpus name to query it since they cannot list corpora.

### Test as Admin (Full Access)

```bash
# Terminal 2 - Admin role (different port)
cd /Users/mohit.santosh/Downloads/adk-rag-agent-main
export USER_ROLE=admin
export USER_ID=admin_user
export USER_EMAIL=admin@company.com
adk web master_rag_agent --port 8001

# Access: http://localhost:8001
```

**What you can do:**
- ✅ Everything: Full access to all operations

## Quick Test Script

Save this as `test_auth.sh`:

```bash
#!/bin/bash

echo "=== Testing Authorization System ==="
echo ""

# Test 1: User role
echo "Test 1: Starting agent with USER role on port 8000..."
USER_ROLE=user USER_ID=test_user adk web --port 8000 &
USER_PID=$!

echo "→ User can list and query, but cannot create/delete"
echo "→ Access: http://localhost:8000"
echo ""

sleep 3

# Test 2: Admin role
echo "Test 2: Starting agent with ADMIN role on port 8001..."
USER_ROLE=admin USER_ID=test_admin adk web --port 8001 &
ADMIN_PID=$!

echo "→ Admin has full access to all operations"
echo "→ Access: http://localhost:8001"
echo ""

echo "Press Ctrl+C to stop both servers"
wait
```

Run it:
```bash
chmod +x test_auth.sh
./test_auth.sh
```

## Permission Denied Messages

When a user tries an unauthorized operation, they'll see:

```
Permission denied. User 'john_doe' with role 'user' does not have 
permission 'corpus.create'.
```

The agent will respond with a friendly message like:

```
I'm sorry, but creating corpora requires admin privileges. Your current 
role is 'user'. Please contact your administrator if you need access to 
this feature.
```

## Implementation Details

### Authorization Flow

```
1. User makes request → "Create a corpus called test"
2. Orchestrator routes to Corpus Manager Agent
3. Corpus Manager calls create_corpus tool
4. Tool checks permission via @require_permission decorator
5. auth.py checks user role from tool_context.state
6. If authorized: Execute tool
   If denied: Return permission error
7. Agent receives result and responds to user
```

### Code Structure

```
master_rag_agent/
├── auth.py                    # ← Authorization system
│   ├── ROLE_PERMISSIONS       # Permission definitions
│   ├── check_permission()     # Permission checker
│   ├── require_permission()   # Decorator for tools
│   └── get_default_user_context()  # Reads from env vars
│
├── tools/
│   ├── create_corpus.py       # @require_permission('corpus.create')
│   ├── delete_corpus.py       # @require_permission('corpus.delete')
│   ├── add_data.py            # @require_permission('document.add')
│   ├── delete_document.py     # @require_permission('document.delete')
│   ├── rag_query.py           # @require_permission('document.query')
│   └── list_corpora.py        # @require_permission('corpus.list')
│
└── sub_agents/
    ├── corpus_manager_agent.py  # Handles permission errors gracefully
    └── query_agent.py           # Available to all roles
```

## Testing Scenarios

### Scenario 1: User Tries to Create Corpus

```
You (as user): Create a corpus called test_data

Agent: I'm sorry, but creating corpora requires admin privileges. 
       Your current role is 'user'. This action is restricted to 
       admin users only.
```

### Scenario 2: User Lists and Queries (Success)

```
You (as user): List all my corpora

Agent: Here are the available corpora:
       1. main_documents (created 2 days ago)
       2. research_papers (created 1 week ago)

You (as user): What information is in main_documents about policies?

Agent: [Returns query results - this works for users]
```

### Scenario 3: Admin Full Access

```
You (as admin): Create a corpus called new_corpus

Agent: Successfully created corpus 'new_corpus'

You (as admin): Add this document to new_corpus: [URL]

Agent: Successfully added 1 file to corpus 'new_corpus'
```

## Extending the System

### Adding a New Role

```python
# In auth.py

ROLE_PERMISSIONS = {
    'user': {
        'corpus.list': True,
        'document.query': True,
        # ... other permissions
    },
    'power_user': {  # ← New role
        'corpus.list': True,
        'corpus.create': True,    # Can create
        'corpus.delete': False,   # Cannot delete
        'document.add': True,     # Can add
        'document.delete': False, # Cannot delete
        'document.query': True,
    },
    'admin': {
        # All permissions...
    }
}
```

### Adding a New Permission

```python
# 1. Define permission in ROLE_PERMISSIONS
'document.update': True  # New permission

# 2. Use in tool
@require_permission('document.update')
def update_document(...):
    pass
```

## Production Considerations

**For production deployments**, you'll want to:

1. **Replace environment variables** with proper authentication:
   - OAuth2/OIDC tokens
   - JWT validation
   - Session-based auth

2. **Use a database** for user management:
   - Store user roles in database
   - Support per-user permissions
   - Audit logging

3. **Add middleware** for auth:
   - Validate tokens on each request
   - Inject user context into agent
   - Rate limiting per user

4. **Implement proper API** instead of ADK web:
   - Custom Flask/FastAPI server
   - Authentication endpoints
   - Session management

## Security Notes

⚠️ **Important**: The current implementation is for **local testing only**.

- Environment variables are NOT secure for production
- No authentication, only authorization
- Anyone with access to the server can set env vars
- Suitable for development and testing

For production, implement proper authentication + authorization.

## Troubleshooting

### Issue: All operations denied

**Problem**: Even admin can't do anything

**Solution**: Check environment variables
```bash
echo $USER_ROLE  # Should be 'admin' or 'user'

# If empty, set it:
export USER_ROLE=admin
```

### Issue: Permission errors not showing properly

**Problem**: Getting generic errors instead of permission messages

**Solution**: Check that tools are using the `@require_permission` decorator

### Issue: Role not being recognized

**Problem**: Role doesn't match expected values

**Solution**: Roles are case-sensitive and must be lowercase:
```bash
export USER_ROLE=admin   # ✅ Correct
export USER_ROLE=Admin   # ❌ Won't work (will be converted to 'admin')
export USER_ROLE=ADMIN   # ❌ Won't work (will be converted to 'admin')
```

The system automatically converts to lowercase, but double-check your env vars.

## Summary

✅ **Implemented:**
- Role-based access control (RBAC)
- Two roles: user (read-only) and admin (full access)
- Environment-based configuration
- Permission decorators on all tools
- Clear error messages for unauthorized access

🎯 **Best for:**
- Local development and testing
- Understanding how permissions work
- Prototyping multi-user scenarios

🚀 **Next Steps for Production:**
- Implement proper authentication
- Use database for user management
- Add audit logging
- Deploy with proper auth middleware

