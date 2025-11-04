# Security Configuration Guide

## Overview

The Comux Camelot Service supports optional API key authentication to protect your endpoints from unauthorized access. When enabled, clients must provide a valid API key in the request headers.

## Configuration

### Enable Authentication

Set the `SECURITY_KEY` environment variable to enable API key authentication:

#### Option 1: Using .env file

Create a `.env` file in the project root:

```bash
SECURITY_KEY=your-secret-api-key-here
```

#### Option 2: Using Docker Compose

```bash
SECURITY_KEY=your-secret-api-key docker-compose up -d
```

#### Option 3: Using Docker Run

```bash
docker run -e SECURITY_KEY=your-secret-api-key -p 8000:8000 comux-camelot-service
```

### Disable Authentication

Leave `SECURITY_KEY` unset or empty to allow all requests without authentication:

```bash
docker-compose up -d
```

## Usage

### Making Authenticated Requests

When authentication is enabled, include the `X-API-Key` header in all requests to protected endpoints:

#### cURL Example

```bash
curl -X POST "http://localhost:8000/extract-tables" \
  -H "X-API-Key: your-secret-api-key-here" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample.pdf"
```

#### Using the Test Script

```bash
API_KEY=your-secret-api-key ./test_api.sh extract sample.pdf
```

#### Python Example

```python
import requests

url = "http://localhost:8000/extract-tables"
headers = {
    "X-API-Key": "your-secret-api-key-here"
}
files = {
    "file": open("sample.pdf", "rb")
}

response = requests.post(url, headers=headers, files=files)
print(response.json())
```

#### JavaScript/Node.js Example

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

const form = new FormData();
form.append('file', fs.createReadStream('sample.pdf'));

axios.post('http://localhost:8000/extract-tables', form, {
  headers: {
    ...form.getHeaders(),
    'X-API-Key': 'your-secret-api-key-here'
  }
})
.then(response => console.log(response.data))
.catch(error => console.error(error.response.data));
```

## Protected Endpoints

The following endpoints require authentication when `SECURITY_KEY` is set:

- `POST /extract-tables` - Table extraction endpoint

## Public Endpoints

The following endpoints are always accessible without authentication:

- `GET /health` - Health check
- `GET /` - Root/service information
- `GET /docs` - Swagger UI documentation
- `GET /redoc` - ReDoc documentation

## Error Responses

### Missing API Key (401 Unauthorized)

When `SECURITY_KEY` is set but no `X-API-Key` header is provided:

```json
{
  "detail": "Missing API key. Please provide X-API-Key header."
}
```

### Invalid API Key (403 Forbidden)

When the provided API key doesn't match the configured `SECURITY_KEY`:

```json
{
  "detail": "Invalid API key"
}
```

## Best Practices

1. **Use Strong Keys**: Generate a strong, random API key:
   ```bash
   openssl rand -hex 32
   ```

2. **Keep Keys Secret**: Never commit API keys to version control
   - Add `.env` to `.gitignore`
   - Use secrets management in production

3. **Rotate Keys Regularly**: Change API keys periodically for security

4. **Use HTTPS**: Always use HTTPS in production to protect API keys in transit

5. **Environment-Specific Keys**: Use different keys for development, staging, and production

6. **Monitor Access**: Log and monitor API access patterns for suspicious activity

## Testing Security

Test your security configuration:

```bash
# Test without key (should fail)
curl -X POST "http://localhost:8000/extract-tables" \
  -F "file=@sample.pdf"

# Test with wrong key (should fail)
curl -X POST "http://localhost:8000/extract-tables" \
  -H "X-API-Key: wrong-key" \
  -F "file=@sample.pdf"

# Test with correct key (should work)
curl -X POST "http://localhost:8000/extract-tables" \
  -H "X-API-Key: your-secret-api-key" \
  -F "file=@sample.pdf"
```

## Production Deployment

For production deployments:

1. **Always enable authentication** by setting `SECURITY_KEY`
2. Use environment variables or secrets management (AWS Secrets Manager, Azure Key Vault, etc.)
3. Configure HTTPS/TLS
4. Implement rate limiting at the reverse proxy level
5. Monitor and log all API access
6. Consider implementing multiple API keys for different clients
7. Add IP whitelisting if applicable

## Troubleshooting

### Issue: Requests are denied even with correct key

**Solution**: 
- Verify the key is set correctly in the environment
- Check for trailing spaces in the key
- Restart the service after changing the key
- Verify the header name is exactly `X-API-Key` (case-sensitive)

### Issue: Service doesn't require authentication

**Solution**:
- Verify `SECURITY_KEY` environment variable is set
- Check service logs to confirm the key is loaded
- Restart the service after setting the key

### Issue: Getting 401/403 on health endpoint

**Solution**:
- Health endpoint should never require authentication
- Check if you're hitting the correct endpoint (`/health` not `/extract-tables`)
- Report as a bug if health endpoint requires authentication

## Support

For security-related questions or to report vulnerabilities, please contact the development team.
