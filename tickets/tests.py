from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Category, Ticket


class CategoryTests(APITestCase):
    url = '/api/categories/'

    def sign_in(self, role='customer', **kwargs):
        user = get_user_model().objects.create_user(
            username=role, role=role, **kwargs
        )
        self.client.force_authenticate(user)
        return self.client.get('/api/users/me/').data

    def test_django_superuser_with_default_role_can_add_persian_name(self):
        profile = self.sign_in(is_superuser=True, is_staff=True)
        self.assertTrue(profile['can_manage_categories'])
        result = self.client.post(self.url, {'name': '  پشتیبانی  فنی  '})
        self.assertEqual(result.status_code, 201)
        self.assertEqual(result.data['name'], 'پشتیبانی فنی')
        self.assertTrue(result.data['slug'])
        self.assertEqual(self.client.post(self.url, {'name': 'پشتیبانی فنی'}).status_code, 400)
        self.assertEqual(self.client.post(self.url, {'name': '   '}).status_code, 400)

    def test_app_admin_can_create_update_and_delete(self):
        self.assertTrue(self.sign_in('admin')['can_manage_categories'])
        result = self.client.post(self.url, {'name': 'مالی', 'slug': 'billing'})
        self.assertEqual(result.status_code, 201)
        detail = f"{self.url}{result.data['id']}/"
        updated = self.client.patch(detail, {'name': 'پرداخت'})
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data['slug'], 'billing')
        self.assertEqual(self.client.delete(detail).status_code, 204)

    def test_only_managers_can_write(self):
        category = Category.objects.create(name='فنی', slug='technical')
        detail = f'{self.url}{category.pk}/'
        self.assertEqual(self.client.get(self.url).status_code, 401)
        for role in ('support', 'customer'):
            with self.subTest(role=role):
                self.assertFalse(self.sign_in(role)['can_manage_categories'])

                self.assertEqual(self.client.post(self.url, {'name': 'مالی'}).status_code, 403)
                self.assertEqual(self.client.patch(detail, {'name': 'جدید'}).status_code, 403)
                self.assertEqual(self.client.put(detail, {'name': 'جدید'}).status_code, 403)
                self.assertEqual(self.client.delete(detail).status_code, 403)

    def test_support_can_still_select_a_category(self):
        self.assertTrue(self.sign_in('support')['can_view_categories'])
        category = Category.objects.create(name='نرم‌افزار', slug='software')
        self.assertEqual(self.client.get(self.url).data['results'][0]['id'], category.pk)
        result = self.client.post('/api/tickets/', {
            'category': category.pk, 'title': 'آزمایش', 'description': 'توضیحات تیکت',
        })
        self.assertEqual(result.status_code, 201)
        self.assertEqual(result.data['category_name'], category.name)

    def test_customer_can_submit_without_access_to_categories(self):
        self.assertFalse(self.sign_in()['can_view_categories'])
        category = Category.objects.create(name='داخلی', slug='internal')
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.get(f'{self.url}{category.pk}/').status_code, 403)
        url = '/api/tickets/'
        payload = {'title': 'درخواست مشتری', 'description': 'توضیحات تیکت'}
        self.assertEqual(self.client.post(url, {**payload, 'category': category.pk}).status_code, 403)
        result = self.client.post(url, payload)
        self.assertEqual(result.status_code, 201)
        ticket = Ticket.objects.get(pk=result.data['id'])
        self.assertIsNone(ticket.category_id)

        ticket.category = category
        ticket.save()
        detail = f'{url}{ticket.pk}/'
        self.assertEqual(self.client.patch(detail, {'category': None}, format='json').status_code, 403)
        ticket.refresh_from_db()
        self.assertEqual(ticket.category_id, category.pk)
        listing = self.client.get(url, {'category': 'invalid'}).data['results']
        self.assertEqual(len(listing), 1)
        for data in (result.data, listing[0], self.client.get(detail).data):
            self.assertNotIn('category', data)
            self.assertNotIn('category_name', data)
