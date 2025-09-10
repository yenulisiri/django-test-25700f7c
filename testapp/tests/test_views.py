from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the client

    def test_get_endpoint(self):
        Calculation.objects.create(num1=5.0, num2=2.0, operation='multiply')
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_post_endpoint_add_positive(self):
        url = reverse('calculation-list')
        data = {'num1': 42.12, 'num2': 27.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 69.12)

    def test_post_endpoint_add_negative(self):
        url = reverse('calculation-list')
        data = {'num1': -42.12, 'num2': -27.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -69.12)

    def test_post_endpoint_add_invalid_input(self):
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 27.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_post_endpoint_add_exceeds_max_float(self):
        import sys
        url = reverse('calculation-list')
        max_float = sys.float_info.max
        data = {'num1': max_float, 'num2': max_float, 'operation': 'add'}

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_endpoint_subtract_positive(self):
        url = reverse('calculation-list')
        data = {'num1': 10.5, 'num2': 5.25, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.25)

    def test_post_endpoint_subtract_negative_from_positive(self):
        url = reverse('calculation-list')
        data = {'num1': 5.0, 'num2': -2.5, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.5)

    def test_post_endpoint_subtract_invalid_input(self):
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 2.5, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_endpoint_subtract_overflow(self):
        import sys
        url = reverse('calculation-list')
        max_float = sys.float_info.max
        data = {'num1': max_float, 'num2': -max_float, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_endpoint_multiply_positive(self):
        url = reverse('calculation-list')
        data = {'num1': 2.0, 'num2': 5.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 10.0)

    def test_post_endpoint_multiply_positive_negative(self):
        url = reverse('calculation-list')
        data = {'num1': 2.0, 'num2': -3.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -6.0)

    def test_post_endpoint_multiply_invalid_input(self):
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 5.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_endpoint_multiply_missing_parameter(self):
        url = reverse('calculation-list')
        data = {'num1': 2.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_endpoint_divide_positive(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_endpoint_divide_negative(self):
        url = reverse('calculation-list')
        data = {'num1': -10.0, 'num2': -2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_endpoint_divide_by_zero(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

    def test_post_endpoint_divide_invalid_numerator(self):
        url = reverse('calculation-list')
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_persist_valid_calculation_result(self):
        url = reverse('calculation-list')
        data = {'num1': 50.0, 'num2': 50.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 100.0)
        self.assertEqual(Calculation.objects.count(), 1)
        self.assertEqual(Calculation.objects.first().result, 100.0)

    def test_retrieve_persisted_calculation_result(self):
        calculation = Calculation.objects.create(num1=25.0, num2=25.0, operation='add')
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 50.0)

    def test_reject_update_with_invalid_calculation_result_nan(self):

        calculation = Calculation.objects.create(num1=1.0, num2=1.0, operation='add') # Create a calculation object
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})

        data = {'num1': float('nan'), 'num2': 1.0, 'operation': 'add'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_all_calculations(self):
        Calculation.objects.create(num1=10.0, num2=5.0, operation='add')
        url = reverse('calculation-list')
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_delete_calculation_detail(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='add')
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_get_calculation_detail_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_calculation_detail_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})
        data = {'num1': 10.0, 'num2': 5.0, 'operation': 'add'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_calculation_detail_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)