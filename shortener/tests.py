import json

from django.test import Client, TestCase
from django.urls import reverse

from .models import ShortURL


class ShortenerTests(TestCase):
    def test_index_page_loads(self):
        response = self.client.get(reverse('shortener:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'URL Shortener')

    def test_invalid_url_shows_error(self):
        response = self.client.post(reverse('shortener:index'), {'original_url': 'not a url'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Enter a valid URL')
        self.assertEqual(ShortURL.objects.count(), 0)

    def test_valid_url_creates_short_link(self):
        response = self.client.post(
            reverse('shortener:index'), {'original_url': 'https://www.djangoproject.com/'}
        )
        link = ShortURL.objects.get()
        self.assertEqual(len(link.short_code), 6)
        self.assertRedirects(response, f"{reverse('shortener:index')}?new={link.short_code}")

        result_page = self.client.get(response['Location'])
        self.assertContains(result_page, 'Your short link is ready')
        self.assertContains(result_page, f'/{link.short_code}')

    def test_short_link_redirects_and_counts_clicks(self):
        link = ShortURL.objects.create(original_url='https://www.djangoproject.com/')
        response = self.client.get(reverse('shortener:follow', args=[link.short_code]))
        self.assertRedirects(response, link.original_url, fetch_redirect_response=False)
        link.refresh_from_db()
        self.assertEqual(link.clicks, 1)

    def test_unknown_code_returns_404(self):
        response = self.client.get(reverse('shortener:follow', args=['nope42']))
        self.assertEqual(response.status_code, 404)




class ApiTests(TestCase):
    def setUp(self):
        self.link = ShortURL.objects.create(original_url='https://example.com/old')
        self.api_url = reverse('shortener:api_short_url', args=[self.link.short_code])
        self.stats_url = reverse('shortener:api_stats', args=[self.link.short_code])

    def put_json(self, url, data):
        return self.client.put(url, data=json.dumps(data), content_type='application/json')

    # --- retrieve ---

    def test_get_returns_link(self):
        response = self.client.get(self.api_url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['url'], 'https://example.com/old')
        self.assertEqual(data['shortCode'], self.link.short_code)
        self.assertEqual(set(data), {'id', 'url', 'shortCode', 'createdAt', 'updatedAt'})

    def test_get_unknown_code_returns_404(self):
        response = self.client.get(reverse('shortener:api_short_url', args=['nope42']))
        self.assertEqual(response.status_code, 404)

    # --- update ---

    def test_anyone_can_update(self):
        response = self.put_json(self.api_url, {'url': 'https://example.com/new'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['url'], 'https://example.com/new')
        self.link.refresh_from_db()
        self.assertEqual(self.link.original_url, 'https://example.com/new')
        self.assertGreater(self.link.updated_at, self.link.created_at)

    def test_update_invalid_url_returns_400(self):
        response = self.put_json(self.api_url, {'url': 'not a url'})
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json())
        self.link.refresh_from_db()
        self.assertEqual(self.link.original_url, 'https://example.com/old')

    def test_update_missing_url_or_bad_json_returns_400(self):
        self.assertEqual(self.put_json(self.api_url, {}).status_code, 400)
        response = self.client.put(self.api_url, data='{oops', content_type='application/json')
        self.assertEqual(response.status_code, 400)

    def test_update_unknown_code_returns_404(self):
        url = reverse('shortener:api_short_url', args=['nope42'])
        self.assertEqual(self.put_json(url, {'url': 'https://example.com/'}).status_code, 404)

    # --- delete ---

    def test_anyone_can_delete_returns_204(self):
        response = self.client.delete(self.api_url)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b'')
        self.assertFalse(ShortURL.objects.filter(pk=self.link.pk).exists())

    def test_delete_unknown_code_returns_404(self):
        self.client.delete(self.api_url)
        self.assertEqual(self.client.delete(self.api_url).status_code, 404)

    def test_works_without_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.put(self.api_url, data='{"url": "https://example.com/x"}',
                                    content_type='application/json').status_code, 200)
        self.assertEqual(client.delete(self.api_url).status_code, 204)

    # --- stats ---

    def test_stats_returns_access_count(self):
        follow_url = reverse('shortener:follow', args=[self.link.short_code])
        for _ in range(3):
            self.client.get(follow_url)
        response = self.client.get(self.stats_url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['accessCount'], 3)
        self.assertEqual(data['shortCode'], self.link.short_code)
        self.assertEqual(set(data), {'id', 'url', 'shortCode', 'createdAt', 'updatedAt', 'accessCount'})

    def test_stats_unknown_code_returns_404(self):
        response = self.client.get(reverse('shortener:api_stats', args=['nope42']))
        self.assertEqual(response.status_code, 404)

    def test_stats_only_allows_get(self):
        self.assertEqual(self.client.post(self.stats_url).status_code, 405)

    # --- page ---

    def test_page_shows_edit_and_delete_to_everyone(self):
        response = self.client.get(reverse('shortener:index'))
        self.assertContains(response, 'js-edit')
        self.assertContains(response, 'js-delete')
        self.assertNotContains(response, 'Admin login')
