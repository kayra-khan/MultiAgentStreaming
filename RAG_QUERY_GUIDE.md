# RAG Query API Guide

Complete guide for querying your ingested documents via API.

## 🎯 Two Ways to Query

### 1. **Direct RAG Query** (NEW - Recommended)
Fast, direct access to your knowledge base without agent overhead.

### 2. **Via AG2 Agent**
Full conversational agent that can combine RAG with web search, browsing, etc.

---

## 🚀 Method 1: Direct RAG Query (Fastest)

### Endpoint
```
POST /api/ingestion/query
```

### Parameters
- `query` (required): Your question or search query
- `tenant_id` (optional): Tenant identifier (default: "tenant_123")
- `top_k` (optional): Number of results to retrieve (default: 5)

### Examples

**cURL:**
```bash
# Simple query
curl -X POST "http://localhost:8000/api/ingestion/query?query=What%20are%20the%20payment%20terms?&tenant_id=tenant_123&top_k=5"

# With form data
curl -X POST "http://localhost:8000/api/ingestion/query" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "query=What are the liability clauses?&tenant_id=tenant_123&top_k=3"
```

**Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/ingestion/query",
    params={
        "query": "What are the payment terms in the contract?",
        "tenant_id": "tenant_123",
        "top_k": 5
    }
)

result = response.json()
print(result["answer"])
```

**JavaScript/Fetch:**
```javascript
const response = await fetch(
    'http://localhost:8000/api/ingestion/query?' +
    new URLSearchParams({
        query: 'What are the payment terms?',
        tenant_id: 'tenant_123',
        top_k: 5
    }),
    { method: 'POST' }
);

const result = await response.json();
console.log(result.answer);
```

**C# (Blazor):**
```csharp
var response = await httpClient.PostAsync(
    "/api/ingestion/query?" +
    $"query={Uri.EscapeDataString("What are the payment terms?")}" +
    $"&tenant_id=tenant_123" +
    $"&top_k=5",
    null
);

var result = await response.Content.ReadFromJsonAsync<QueryResponse>();
Console.WriteLine(result.Answer);
```

### Response Format

```json
{
    "query": "What are the payment terms?",
    "answer": "The payment terms specify net 30 days...\n\n**Sources:**\n- contract.pdf (score: 0.92)\n- agreement.docx (score: 0.87)",
    "tenant_id": "tenant_123",
    "top_k": 5
}
```

### Response Model (C#)

```csharp
public class QueryResponse
{
    [JsonPropertyName("query")]
    public string Query { get; set; }

    [JsonPropertyName("answer")]
    public string Answer { get; set; }

    [JsonPropertyName("tenant_id")]
    public string TenantId { get; set; }

    [JsonPropertyName("top_k")]
    public int TopK { get; set; }
}
```

---

## 🤖 Method 2: Via AG2 Agent

Full conversational agent with RAG + web search + browser capabilities.

### Endpoint
```
POST /api/chat/ag2
```

### Request Body
```json
{
    "message": "What are the payment terms in the contract?",
    "model": "gpt-5.1"
}
```

### Examples

**cURL:**
```bash
curl -X POST "http://localhost:8000/api/chat/ag2" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Search the knowledge base for payment terms",
    "model": "gpt-5.1"
  }'
```

**Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/chat/ag2",
    json={
        "message": "What information is in the knowledge base?",
        "model": "gpt-5.1"
    },
    stream=True
)

# Stream the response
for line in response.iter_lines():
    if line:
        print(line.decode('utf-8'))
```

**C# (Blazor):**
```csharp
var request = new { message = "What are the payment terms?", model = "gpt-5.1" };
var response = await httpClient.PostAsJsonAsync("/api/chat/ag2", request);

// Note: This endpoint returns Server-Sent Events (streaming)
// You'll need to handle the stream accordingly
```

### Response Format

Streaming response (Server-Sent Events):
```
data: {"content": "Based on the knowledge base...", "role": "assistant", "sender": "rag_agent", "model": "gpt-5.1"}

data: {"content": "\n\nSources:\n- contract.pdf", "role": "assistant", "sender": "rag_agent", "model": "gpt-5.1"}
```

---

## 📊 Comparison

| Feature | Direct RAG Query | AG2 Agent |
|---------|------------------|-----------|
| **Speed** | ⚡ Fast (1-3s) | 🐢 Slower (5-15s) |
| **Response** | Direct answer | Conversational |
| **Sources** | ✅ Included | ✅ Included |
| **Web Search** | ❌ No | ✅ Yes |
| **Browser** | ❌ No | ✅ Yes |
| **Multi-Agent** | ❌ No | ✅ Yes |
| **Streaming** | ❌ No | ✅ Yes |
| **Use Case** | Simple Q&A | Complex tasks |

---

## 💡 Best Practices

### 1. Choose the Right Method

**Use Direct RAG Query when:**
- You just want to search your documents
- Speed is important
- You have a simple question
- You don't need web search or browsing

**Use AG2 Agent when:**
- You want conversational interaction
- You need to combine knowledge base + web search
- You want the agent to reason and plan
- You need multi-step task execution

### 2. Optimize top_k

```python
# For precise questions
top_k = 3  # Faster, more focused

# For broad questions
top_k = 10  # More context, but slower

# Default (good balance)
top_k = 5
```

### 3. Handle Empty Results

```python
response = requests.post(
    "http://localhost:8000/api/ingestion/query",
    params={"query": "payment terms", "tenant_id": "tenant_123"}
)

result = response.json()

if "no information" in result["answer"].lower():
    print("No relevant documents found")
else:
    print(result["answer"])
```

### 4. Multi-Tenant Queries

```python
# Query different tenants
tenants = ["legal_firm_123", "accounting_456", "hr_789"]

for tenant_id in tenants:
    result = query_rag(
        query="What are the policies?",
        tenant_id=tenant_id
    )
    print(f"{tenant_id}: {result['answer']}")
```

---

## 🔧 Complete Examples

### Python RAG Query Service

```python
import requests
from typing import Optional

class RAGQueryService:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url

    def query(
        self,
        question: str,
        tenant_id: str = "tenant_123",
        top_k: int = 5
    ) -> dict:
        """Query the RAG system"""
        response = requests.post(
            f"{self.base_url}/api/ingestion/query",
            params={
                "query": question,
                "tenant_id": tenant_id,
                "top_k": top_k
            }
        )
        response.raise_for_status()
        return response.json()

    def get_collection_info(self, tenant_id: str = "tenant_123") -> dict:
        """Check if documents are available"""
        response = requests.get(
            f"{self.base_url}/api/ingestion/collection/info",
            params={"tenant_id": tenant_id}
        )
        response.raise_for_status()
        return response.json()


# Usage
rag = RAGQueryService()

# Check collection first
info = rag.get_collection_info("tenant_123")
print(f"Collection has {info['points_count']} documents")

# Query
result = rag.query("What are the payment terms?")
print(result["answer"])
```

### C# RAG Query Service (Blazor)

```csharp
public class RagQueryService
{
    private readonly HttpClient _httpClient;

    public RagQueryService(HttpClient httpClient)
    {
        _httpClient = httpClient;
    }

    public async Task<QueryResponse> QueryAsync(
        string question,
        string tenantId = "tenant_123",
        int topK = 5,
        CancellationToken cancellationToken = default)
    {
        var queryParams = $"?query={Uri.EscapeDataString(question)}" +
                         $"&tenant_id={tenantId}" +
                         $"&top_k={topK}";

        var response = await _httpClient.PostAsync(
            $"/api/ingestion/query{queryParams}",
            null,
            cancellationToken);

        response.EnsureSuccessStatusCode();

        return await response.Content.ReadFromJsonAsync<QueryResponse>(
            cancellationToken: cancellationToken)
            ?? throw new Exception("Failed to deserialize response");
    }

    public async Task<CollectionInfo> GetCollectionInfoAsync(
        string tenantId = "tenant_123",
        CancellationToken cancellationToken = default)
    {
        var response = await _httpClient.GetAsync(
            $"/api/ingestion/collection/info?tenant_id={tenantId}",
            cancellationToken);

        response.EnsureSuccessStatusCode();

        return await response.Content.ReadFromJsonAsync<CollectionInfo>(
            cancellationToken: cancellationToken)
            ?? throw new Exception("Failed to get collection info");
    }
}

// Usage in Blazor component
@inject RagQueryService RagService

@code {
    private async Task SearchDocuments()
    {
        try
        {
            var result = await RagService.QueryAsync(
                "What are the payment terms?",
                tenantId: "tenant_123",
                topK: 5
            );

            Console.WriteLine(result.Answer);
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"Query failed: {ex.Message}");
        }
    }
}
```

---

## 🎯 Quick Start

1. **Ingest documents** (if you haven't already):
   ```bash
   curl -X POST "http://localhost:8000/api/ingestion/upload" \
     -F "file=@document.pdf" \
     -F "tenant_id=tenant_123"
   ```

2. **Query directly**:
   ```bash
   curl -X POST "http://localhost:8000/api/ingestion/query?query=What%20is%20this%20about?&tenant_id=tenant_123"
   ```

3. **Get results instantly!** ⚡

---

## 📚 See Also

- [Document Ingestion Guide](README_INGESTION.md)
- [Blazor Integration](BLAZOR_INTEGRATION.md)
- [API Documentation](http://localhost:8000/docs)

**You're ready to query your knowledge base!** 🚀
