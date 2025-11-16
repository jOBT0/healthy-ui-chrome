# Fact-Check API Setup

The fact-checking feature uses Google's Fact Check Tools API to search for fact-checks from trusted sources like FactCheck.org, PolitiFact, Snopes, and others.

## Setup Instructions

### 1. Get a Google API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the **Fact Check Tools API**:
   - Go to "APIs & Services" > "Library"
   - Search for "Fact Check Tools API"
   - Click "Enable"
4. Create credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "API Key"
   - Copy your API key

### 2. Set the Environment Variable

**Option A: Set in your shell (temporary)**
```bash
export GOOGLE_API_KEY="your-api-key-here"
```

**Option B: Create a `.env` file (recommended)**
```bash
# In the project root directory
echo "GOOGLE_API_KEY=your-api-key-here" >> .env
```

**Option C: Set when running the server**
```bash
GOOGLE_API_KEY="your-api-key-here" python backend/app.py
```

### 3. Test the Endpoint

Once configured, test with:
```bash
curl "http://127.0.0.1:5000/api/factcheck?queries=climate%20change"
```

Or in your browser:
```
http://127.0.0.1:5000/api/factcheck?queries=climate%20change,global%20warming
```

## API Usage

### Endpoint
```
GET /api/factcheck?queries=query1,query2,query3
```

### Parameters
- `queries` (required): Comma-separated list of search queries

### Example Response
```json
{
  "climate change": [
    {
      "text": "Claim: Climate change is a hoax",
      "claimant": "John Doe",
      "claimDate": "2024-01-15",
      "claimReview": [
        {
          "publisher": {
            "name": "FactCheck.org",
            "site": "factcheck.org"
          },
          "url": "https://www.factcheck.org/...",
          "title": "Climate Change is Real",
          "textualRating": "False",
          "reviewDate": "2024-01-20"
        }
      ]
    }
  ]
}
```

## Notes

- The API has a free tier with usage limits
- Fact-checks are only available for claims that have been checked by fact-checking organizations
- Results depend on what's available in Google's fact-check database
- The API searches for fact-checks related to your query terms, not exact matches

## Error Handling

If the API key is not set, you'll receive:
```json
{
  "error": "Fact-check API not configured",
  "message": "GOOGLE_API_KEY missing",
  "hint": "Set GOOGLE_API_KEY environment variable to enable fact-checking"
}
```


