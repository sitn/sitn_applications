from django.test import SimpleTestCase
from rest_framework import status
from rest_framework.test import APITransactionTestCase


class RegistreFoncierIndexTest(SimpleTestCase):

    def test_index_does_not_exist(self):
        """
        /registre_foncier/ must not expose any data from the land register
        """
        response = self.client.get("/registre_foncier/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class RegistreFoncierTest(APITransactionTestCase):
    databases = {"default", "terris"}

    def test_parcel_dependencies(self):
        """
        This test just checks a PPE part (Tivoli 22)
        """
        url = "/registre_foncier/parcel/dependencies"
        response = self.client.get(url, query_params={"cadastre": "1", "parcel": "15176/A"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("data", response.json())
        data = response.json()['data']
        if data:
            self.assertIn("valid", data)
            self.assertTrue(data["valid"])
            self.assertFalse(data["data"]["op_en_cours"])
            self.assertEqual(len(data["data"]["parents"]), 1)
            parent = data["data"]["parents"][0]
            self.assertTrue(parent["mandatory"])
