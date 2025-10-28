"""
GraphQL Router for FHIR-MCP.

This module provides GraphQL endpoints with:
- GraphiQL interactive interface
- Query execution
- Mutation execution
- WebSocket subscriptions for real-time updates
- Authentication integration
- Error handling
"""

from typing import Optional
from fastapi import APIRouter, Request, HTTPException, Depends, WebSocket
from fastapi.responses import HTMLResponse
from strawberry.fastapi import GraphQLRouter as StrawberryGraphQLRouter
from loguru import logger

from .graphql_schema import schema
from .fhir_client import get_fhir_client
from .auth import verify_token
from .audit import audit


# GraphQL Router
graphql_router = APIRouter(prefix="/graphql", tags=["GraphQL"])


async def get_context(request: Request) -> dict:
    """
    Build GraphQL context with FHIR client and authentication.
    
    Args:
        request: FastAPI request object
        
    Returns:
        Context dictionary for GraphQL resolvers
    """
    context = {
        "request": request,
        "fhir_client": None,
        "user": None
    }
    
    # Get auth token
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
        try:
            claims = await verify_token(token)
            context["user"] = claims
            
            # Initialize FHIR client
            fhir_client = await get_fhir_client()
            context["fhir_client"] = fhir_client
            
            # Audit log
            await audit(
                user_id=claims.get("sub"),
                action="graphql_query",
                resource_type="GraphQL",
                details={"endpoint": str(request.url)}
            )
        except Exception as e:
            logger.warning(f"GraphQL auth failed: {e}")
            # Continue without auth for public queries
    
    return context


# Create Strawberry GraphQL router with WebSocket support
strawberry_router = StrawberryGraphQLRouter(
    schema=schema,
    context_getter=get_context,
    graphiql=True,  # Enable GraphiQL interface
    subscription_protocols=["graphql-ws", "graphql-transport-ws"]  # WebSocket protocols
)


@graphql_router.get("/", response_class=HTMLResponse)
async def graphiql_interface():
    """
    Serve GraphiQL interactive interface.
    
    GraphiQL provides:
    - Query editor with syntax highlighting
    - Auto-completion
    - Documentation explorer
    - Query history
    """
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>FHIR GraphQL Explorer</title>
        <link rel="stylesheet" href="https://unpkg.com/graphiql@2.4.0/graphiql.min.css" />
        <style>
            body {
                margin: 0;
                height: 100vh;
                overflow: hidden;
            }
            #graphiql {
                height: 100vh;
            }
            .graphiql-container {
                font-family: 'Courier New', Courier, monospace;
            }
        </style>
    </head>
    <body>
        <div id="graphiql">Loading...</div>
        <script
            crossorigin
            src="https://unpkg.com/react@18/umd/react.production.min.js"
        ></script>
        <script
            crossorigin
            src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"
        ></script>
        <script
            crossorigin
            src="https://unpkg.com/graphiql@2.4.0/graphiql.min.js"
        ></script>
        <script>
            const fetcher = GraphiQL.createFetcher({
                url: '/graphql',
                headers: {
                    'Authorization': 'Bearer ' + (localStorage.getItem('token') || ''),
                },
            });
            
            const root = ReactDOM.createRoot(document.getElementById('graphiql'));
            root.render(
                React.createElement(GraphiQL, {
                    fetcher: fetcher,
                    defaultEditorToolsVisibility: true,
                    headerEditorEnabled: true,
                    defaultQuery: `# Welcome to FHIR GraphQL Explorer!
# 
# Example queries:

# 1. Get a patient by ID
query GetPatient {
  patient(id: "example-patient-id") {
    id
    name {
      family
      given
    }
    gender
    birthDate
  }
}

# 2. Search for patients
query SearchPatients {
  patients(name: "Smith", limit: 10) {
    total
    hasNextPage
    items {
      id
      name {
        text
        family
        given
      }
      gender
      birthDate
    }
  }
}

# 3. Get observations for a patient
query GetObservations {
  observations(patient: "Patient/example", limit: 20) {
    total
    items {
      id
      status
      code {
        text
      }
      value
      effectiveDateTime
    }
  }
}

# 4. Get conditions for a patient
query GetConditions {
  conditions(patient: "Patient/example") {
    total
    items {
      id
      code {
        text
      }
      clinicalStatus {
        text
      }
      recordedDate
    }
  }
}
`,
                })
            );
            
            // Token management
            function setAuthToken(token) {
                localStorage.setItem('token', token);
                location.reload();
            }
            
            function clearAuthToken() {
                localStorage.removeItem('token');
                location.reload();
            }
            
            // Expose to console
            window.setAuthToken = setAuthToken;
            window.clearAuthToken = clearAuthToken;
            
            console.log('FHIR GraphQL Explorer');
            console.log('Set auth token: window.setAuthToken("your-token-here")');
            console.log('Clear auth token: window.clearAuthToken()');
        </script>
    </body>
    </html>
    """


@graphql_router.post("/")
async def graphql_endpoint(request: Request):
    """
    GraphQL query endpoint.
    
    Accepts POST requests with GraphQL queries.
    """
    return await strawberry_router.handle_http(request)


@graphql_router.get("/schema")
async def graphql_schema_endpoint():
    """
    Get GraphQL schema as SDL (Schema Definition Language).
    
    Returns:
        Schema in SDL format for client code generation
    """
    return {
        "schema": str(schema),
        "introspection": schema.introspect()
    }


@graphql_router.get("/docs", response_class=HTMLResponse)
async def graphql_docs():
    """
    GraphQL API documentation page.
    """
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>FHIR GraphQL API Documentation</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                line-height: 1.6;
            }
            h1 { color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }
            h2 { color: #34495e; margin-top: 30px; }
            h3 { color: #555; }
            code {
                background: #f4f4f4;
                padding: 2px 6px;
                border-radius: 3px;
                font-family: 'Courier New', monospace;
            }
            pre {
                background: #2c3e50;
                color: #ecf0f1;
                padding: 15px;
                border-radius: 5px;
                overflow-x: auto;
            }
            pre code {
                background: none;
                color: inherit;
            }
            .example {
                background: #e8f4f8;
                padding: 15px;
                border-left: 4px solid #3498db;
                margin: 15px 0;
            }
            .nav {
                background: #34495e;
                color: white;
                padding: 15px;
                border-radius: 5px;
                margin-bottom: 20px;
            }
            .nav a {
                color: #3498db;
                text-decoration: none;
                margin-right: 20px;
            }
            .nav a:hover {
                text-decoration: underline;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin: 15px 0;
            }
            th, td {
                border: 1px solid #ddd;
                padding: 12px;
                text-align: left;
            }
            th {
                background: #3498db;
                color: white;
            }
            tr:nth-child(even) {
                background: #f2f2f2;
            }
        </style>
    </head>
    <body>
        <div class="nav">
            <strong>Navigation:</strong>
            <a href="#overview">Overview</a>
            <a href="#queries">Queries</a>
            <a href="#examples">Examples</a>
            <a href="#pagination">Pagination</a>
            <a href="#auth">Authentication</a>
            <a href="/graphql">GraphiQL Explorer</a>
        </div>
        
        <h1 id="overview">🔷 FHIR GraphQL API Documentation</h1>
        
        <p>
            This GraphQL API provides a flexible and efficient way to query FHIR resources.
            Unlike REST, GraphQL allows you to request exactly the data you need in a single query.
        </p>
        
        <h2>✨ Features</h2>
        <ul>
            <li>Query multiple related resources in a single request</li>
            <li>Request only the fields you need</li>
            <li>Built-in pagination support</li>
            <li>Type-safe queries with full introspection</li>
            <li>Interactive GraphiQL explorer</li>
        </ul>
        
        <h2 id="queries">📋 Available Queries</h2>
        
        <table>
            <tr>
                <th>Query</th>
                <th>Description</th>
                <th>Parameters</th>
            </tr>
            <tr>
                <td><code>patient(id)</code></td>
                <td>Get a single patient</td>
                <td>id: String!</td>
            </tr>
            <tr>
                <td><code>patients(...)</code></td>
                <td>Search patients</td>
                <td>name, identifier, birthDate, gender, limit, offset</td>
            </tr>
            <tr>
                <td><code>observation(id)</code></td>
                <td>Get a single observation</td>
                <td>id: String!</td>
            </tr>
            <tr>
                <td><code>observations(...)</code></td>
                <td>Search observations</td>
                <td>patient, code, category, date, status, limit, offset</td>
            </tr>
            <tr>
                <td><code>condition(id)</code></td>
                <td>Get a single condition</td>
                <td>id: String!</td>
            </tr>
            <tr>
                <td><code>conditions(...)</code></td>
                <td>Search conditions</td>
                <td>patient, code, clinicalStatus, category, limit, offset</td>
            </tr>
            <tr>
                <td><code>practitioner(id)</code></td>
                <td>Get a single practitioner</td>
                <td>id: String!</td>
            </tr>
            <tr>
                <td><code>organization(id)</code></td>
                <td>Get a single organization</td>
                <td>id: String!</td>
            </tr>
            <tr>
                <td><code>encounter(id)</code></td>
                <td>Get a single encounter</td>
                <td>id: String!</td>
            </tr>
            <tr>
                <td><code>medicationRequest(id)</code></td>
                <td>Get a medication request</td>
                <td>id: String!</td>
            </tr>
            <tr>
                <td><code>allergyIntolerance(id)</code></td>
                <td>Get an allergy intolerance</td>
                <td>id: String!</td>
            </tr>
        </table>
        
        <h2 id="examples">💡 Query Examples</h2>
        
        <h3>1. Get Patient with Specific Fields</h3>
        <div class="example">
            <pre><code>query {
  patient(id: "example") {
    id
    name {
      family
      given
    }
    gender
    birthDate
    telecom {
      system
      value
    }
  }
}</code></pre>
        </div>
        
        <h3>2. Search Patients with Pagination</h3>
        <div class="example">
            <pre><code>query {
  patients(name: "Smith", gender: "female", limit: 10, offset: 0) {
    total
    hasNextPage
    nextPageToken
    items {
      id
      name {
        text
      }
      birthDate
    }
  }
}</code></pre>
        </div>
        
        <h3>3. Get Observations for Patient</h3>
        <div class="example">
            <pre><code>query {
  observations(patient: "Patient/example", limit: 20) {
    total
    items {
      id
      status
      code {
        coding
        text
      }
      value
      effectiveDateTime
      performer {
        reference
        display
      }
    }
  }
}</code></pre>
        </div>
        
        <h3>4. Complex Query with Multiple Resources</h3>
        <div class="example">
            <pre><code>query PatientSummary {
  patient(id: "example") {
    id
    name {
      text
    }
    gender
    birthDate
  }
  
  observations(patient: "Patient/example", limit: 5) {
    total
    items {
      id
      code {
        text
      }
      value
    }
  }
  
  conditions(patient: "Patient/example") {
    total
    items {
      id
      code {
        text
      }
      clinicalStatus {
        text
      }
    }
  }
}</code></pre>
        </div>
        
        <h2 id="pagination">📄 Pagination</h2>
        
        <p>
            Search queries return a connection type with pagination support:
        </p>
        
        <div class="example">
            <pre><code>type PatientConnection {
  total: Int!          # Total number of results
  hasNextPage: Boolean! # Whether more pages exist
  nextPageToken: String # Token for next page
  items: [Patient!]!   # Current page items
}</code></pre>
        </div>
        
        <p>Example pagination:</p>
        
        <div class="example">
            <pre><code># Page 1
query {
  patients(limit: 10, offset: 0) {
    total
    hasNextPage
    items { id }
  }
}

# Page 2
query {
  patients(limit: 10, offset: 10) {
    total
    hasNextPage
    items { id }
  }
}</code></pre>
        </div>
        
        <h2 id="auth">🔐 Authentication</h2>
        
        <p>
            Include your JWT token in the Authorization header:
        </p>
        
        <div class="example">
            <pre><code>Authorization: Bearer YOUR_JWT_TOKEN</code></pre>
        </div>
        
        <p>
            In GraphiQL, use the console to set your token:
        </p>
        
        <div class="example">
            <pre><code>window.setAuthToken("your-jwt-token-here")</code></pre>
        </div>
        
        <h2>🚀 Getting Started</h2>
        
        <ol>
            <li>Navigate to <a href="/graphql">/graphql</a> to open GraphiQL</li>
            <li>Set your authentication token (if required)</li>
            <li>Use the documentation explorer (Docs button) to browse the schema</li>
            <li>Write your query in the editor</li>
            <li>Press the Play button to execute</li>
        </ol>
        
        <h2>📚 Additional Resources</h2>
        
        <ul>
            <li><a href="/graphql/schema">Download Schema (SDL)</a></li>
            <li><a href="https://graphql.org/learn/">GraphQL Documentation</a></li>
            <li><a href="https://hl7.org/fhir/graphql.html">FHIR GraphQL Specification</a></li>
        </ul>
    </body>
    </html>
    """


# Export router
__all__ = ["graphql_router"]
