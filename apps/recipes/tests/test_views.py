from rest_framework import status
from rest_framework.test import APITestCase

from apps.recipes.models import Recipe, RecipeFavorite, RecipeIngredient
from apps.users.models import User


class RecipeListViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='r@example.com', name='R', password='testpass123',
        )
        self.local = Recipe.objects.create(name='Local Stew', slug='local-stew')
        self.specialty = Recipe.objects.create(
            name='Imported Truffle Risotto', slug='truffle',
            requires_specialty_ingredients=True,
        )

    def test_list_unauthenticated(self):
        response = self.client.get('/api/recipes/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_no_filter_returns_all(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/recipes/')
        names = [r['name'] for r in response.data['data']]
        self.assertIn('Local Stew', names)
        self.assertIn('Imported Truffle Risotto', names)

    def test_list_local_only_true_excludes_specialty(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/recipes/?local_only=true')
        names = [r['name'] for r in response.data['data']]
        self.assertEqual(names, ['Local Stew'])

    def test_prefer_local_applies_silently(self):
        self.user.prefer_local_ingredients = True
        self.user.save()
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/recipes/')
        names = [r['name'] for r in response.data['data']]
        self.assertEqual(names, ['Local Stew'])

    def test_local_only_false_overrides_preference(self):
        self.user.prefer_local_ingredients = True
        self.user.save()
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/recipes/?local_only=false')
        names = [r['name'] for r in response.data['data']]
        self.assertIn('Imported Truffle Risotto', names)


class ShoppingListViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='sl@example.com', name='SL', password='testpass123',
        )
        self.client.force_authenticate(user=self.user)

    def test_empty(self):
        response = self.client.get('/api/recipes/shopping-list/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data']['recipes_included'], [])
        self.assertEqual(response.data['data']['ingredients'], {})

    def test_with_favorites(self):
        pasta = Recipe.objects.create(name='Pasta', slug='pasta')
        RecipeFavorite.objects.create(user=self.user, recipe=pasta)
        RecipeIngredient.objects.create(recipe=pasta, name='Tomato', quantity=2, unit='units', category='produce')
        RecipeIngredient.objects.create(recipe=pasta, name='Pasta', quantity=200, unit='g', category='grains')
        response = self.client.get('/api/recipes/shopping-list/')
        data = response.data['data']
        self.assertEqual(len(data['recipes_included']), 1)
        self.assertIn('produce', data['ingredients'])
        self.assertIn('grains', data['ingredients'])

    def test_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.get('/api/recipes/shopping-list/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
