# URL Shortening Service

A simple URL shortener built with Django. Paste a long URL into the web page to get a short link, or manage links through a small JSON API.

Repository: https://github.com/HassanNazar72/url-shortening-service

## Features

- Web page to shorten URLs, copy the short link, and see recent links with click counts
- Short links redirect to the original URL and count each visit
- Anyone can edit or delete a link, from the page or the API
- JSON API for retrieving, updating, deleting, and getting statistics for a short URL

## Requirements

- Python 3.12 or newer
- Git

## Installation

```bash
git clone https://github.com/HassanNazar72/url-shortening-service.git
cd url-shortening-service
```

Create and activate a virtual environment:

```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

Install the dependencies and create the database:

```bash
pip install -r requirements.txt
python manage.py migrate
```

Start the development server:

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## API

| Method   | Endpoint                     | Description                  | Responses                  |
|----------|------------------------------|------------------------------|----------------------------|
| `GET`    | `/shorten/<shortCode>`       | Get a short URL              | `200`, `404`               |
| `PUT`    | `/shorten/<shortCode>`       | Change the destination URL   | `200`, `400`, `404`        |
| `DELETE` | `/shorten/<shortCode>`       | Delete a short URL           | `204`, `404`               |
| `GET`    | `/shorten/<shortCode>/stats` | Get statistics for a URL     | `200`, `404`               |
| `GET`    | `/<shortCode>`               | Redirect to the original URL | `302`, `404`               |

To create a short URL, use the form on the home page.

### Examples

Update a short URL:

```bash
curl -X PUT http://127.0.0.1:8000/shorten/abc123 \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.example.com/some/updated/url"}'
```

```json
{
  "id": 1,
  "url": "https://www.example.com/some/updated/url",
  "shortCode": "abc123",
  "createdAt": "2026-12-18T12:00:00Z",
  "updatedAt": "2026-12-18T12:30:00Z"
}
```

Delete a short URL (returns `204 No Content`):

```bash
curl -X DELETE http://127.0.0.1:8000/shorten/abc123
```

Get statistics:

```bash
curl http://127.0.0.1:8000/shorten/abc123/stats
```

```json
{
  "id": 1,
  "url": "https://www.example.com/some/updated/url",
  "shortCode": "abc123",
  "createdAt": "2026-12-18T12:00:00Z",
  "updatedAt": "2026-12-18T12:30:00Z",
  "accessCount": 10
}
```

Errors return a JSON body such as `{"error": "Short URL not found."}`.

## Admin site (optional)

Links can also be viewed and managed in Django's admin site. Create an account, then go to http://127.0.0.1:8000/admin/:

```bash
python manage.py createsuperuser
```

## Running tests

```bash
python manage.py test shortener
```
